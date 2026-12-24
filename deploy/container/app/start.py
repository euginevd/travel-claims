"""Runs the app container's four services side by side: the api, the policy lookups, the agent and
the Copilot.

They share a container, not their keys. Each runs as its own user and is given only the settings
listed for it here, so one can't read another's from /proc: the Copilot never sees the api's key,
and only the api is given the application's database URL. One that stops is started again by
itself. Anything else in the container's environment reaches none of them."""

import os
import signal
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
from collections.abc import Mapping
from dataclasses import dataclass

# What any program needs, and nothing secret.
SHARED = ("PATH", "LANG", "PYTHONUNBUFFERED", "ENVIRONMENT")
RESTART_SECONDS = 2.0
READY_SECONDS = 180.0
STOP_SECONDS = 8.0


@dataclass(frozen=True)
class Service:
    """One program: who it runs as, what it may read, and where it says it's well."""

    name: str
    uid: int
    command: tuple[str, ...]
    health: str
    settings: tuple[str, ...]


def serve(app: str, port: int) -> str:
    """The uvicorn command for an app, reachable from the other containers."""
    return f"exec uvicorn {app} --factory --host 0.0.0.0 --port {port}"


API = Service(
    name="api",
    uid=10001,
    # Migrate, seed an empty database, then serve.
    command=(
        "sh",
        "-c",
        "chmod 700 /data/receipts && python -m undercover_api.migrate "
        "&& python -m undercover_api.seed && " + serve("undercover_api.main:create_app", 8000),
    ),
    health="http://127.0.0.1:8000/api/health",
    settings=(
        "DATABASE_URL",
        "UNDERCOVER_API_KEY",
        "LOCAL_SIGN_IN",
        "HANDLER_PASSWORD",
        "AGENT_URL",
        "SEED_DATA_DIR",
        "RECEIPTS_DIR",
    ),
)
CONTEXT = Service(
    name="context",
    uid=10002,
    command=("sh", "-c", serve("undercover_context.server:build_app", 8006)),
    health="http://127.0.0.1:8006/health",
    settings=(),
)
AGENT = Service(
    name="agent",
    uid=10003,
    command=("python", "-m", "undercover_agent.start"),
    health="http://127.0.0.1:8080/health",
    settings=(
        "ANTHROPIC_API_KEY",
        "ANTHROPIC_WORKSPACE_ID",
        "UNDERCOVER_API_KEY",
        "UNDERCOVER_API",
        "UNDERCOVER_CONTEXT",
        "CHECKPOINT_DATABASE_URL",
        "REDTEAM_DATA",
        "COPILOT_URL",
    ),
)
# No api key: it acts with each person's own sign-in.
COPILOT = Service(
    name="copilot",
    uid=10004,
    command=("sh", "-c", serve("undercover_copilot.server:build_app", 8090)),
    health="http://127.0.0.1:8090/health",
    settings=(
        "ANTHROPIC_API_KEY",
        "ANTHROPIC_WORKSPACE_ID",
        "UNDERCOVER_API",
        "UNDERCOVER_CONTEXT",
        "CHECKPOINT_DATABASE_URL",
    ),
)
# Each group starts once the one before it answers.
GROUPS = ((API, CONTEXT), (AGENT, COPILOT))


def environment(service: Service, given: Mapping[str, str]) -> dict[str, str]:
    """Only what this service is allowed to see. A setting left empty in .env stays empty."""
    allowed = {*SHARED, *service.settings}
    return {name: value for name, value in given.items() if name in allowed} | {
        "HOME": f"/home/{service.name}"
    }


def healthy(service: Service) -> bool:
    """Whether the service answers on its health address."""
    try:
        # nosemgrep: dynamic-urllib-use-detected - the fixed local addresses above
        with urllib.request.urlopen(service.health, timeout=2) as answer:  # noqa: S310 - fixed, local
            return answer.status == 200  # noqa: PLR2004
    except urllib.error.URLError, OSError:
        return False


def say(name: str, line: str) -> None:
    """One log line, marked with the service it came from."""
    print(f"{name:<7} | {line}", flush=True)


class Runner:
    """Starts the services, keeps them running, and stops them together."""

    def __init__(self, given: Mapping[str, str]) -> None:
        self._given = given
        self._running: dict[str, subprocess.Popen[str]] = {}
        self._lock = threading.Lock()
        self.stopping = threading.Event()

    def _start(self, service: Service) -> subprocess.Popen[str] | None:
        with self._lock:
            if self.stopping.is_set():
                return None
            # nosemgrep: python36-compatibility-Popen1 - the image is Python 3.14
            process = subprocess.Popen(  # noqa: S603 - the fixed commands above
                service.command,
                env=environment(service, self._given),
                user=service.uid,
                group=service.uid,
                extra_groups=[],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                errors="replace",
            )
            self._running[service.name] = process
            return process

    def keep(self, service: Service) -> None:
        """Run one service until the container stops, starting it again if it does."""
        while process := self._start(service):
            for line in process.stdout or ():
                say(service.name, line.rstrip())
            code = process.wait()
            if self.stopping.is_set():
                return
            say(service.name, f"stopped with code {code}; starting it again")
            self.stopping.wait(RESTART_SECONDS)

    def run(self) -> None:
        """The api and the lookups first; once they answer, the two that call them."""
        for group in GROUPS:
            for service in group:
                threading.Thread(target=self.keep, args=(service,), daemon=True).start()
            give_up = time.monotonic() + READY_SECONDS
            while not all(healthy(service) for service in group):
                if self.stopping.wait(0.5):
                    break
                if time.monotonic() > give_up:
                    say("start", "still waiting; starting the rest anyway")
                    break
        self.stopping.wait()
        self.stop()

    def stop(self) -> None:
        """Ask each to finish, then end any that hasn't."""
        with self._lock:
            running = list(self._running.values())
        for process in running:
            process.terminate()
        give_up = time.monotonic() + STOP_SECONDS
        for process in running:
            try:
                process.wait(max(0.1, give_up - time.monotonic()))
            except subprocess.TimeoutExpired:
                process.kill()


def run_as(name: str, command: list[str]) -> None:
    """Become one service, with its user and only its settings, and run a command."""
    service = next(s for group in GROUPS for s in group if s.name == name)
    given = environment(service, os.environ)
    os.setgroups([])
    os.setgid(service.uid)
    os.setuid(service.uid)
    os.execvpe(command[0], command, given)  # noqa: S606 - typed by whoever runs the container


def main() -> int:
    """Run the services. "health" says whether every one answers; "run agent <command>" runs a
    command as one of them."""
    if sys.argv[1:] == ["health"]:
        unwell = [s.name for group in GROUPS for s in group if not healthy(s)]
        print("not answering: " + ", ".join(unwell) if unwell else "all answering")
        return 1 if unwell else 0
    if sys.argv[1:2] == ["run"]:
        run_as(sys.argv[2], sys.argv[3:])
    runner = Runner(os.environ)
    for number in (signal.SIGTERM, signal.SIGINT):
        signal.signal(number, lambda *_: runner.stopping.set())
    runner.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())

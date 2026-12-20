import { Check, Clock, History, Lock, Save } from "lucide-react";
import { useCallback, useEffect, useId, useRef, useState, type SubmitEvent } from "react";
import {
  ApiError,
  SETTING_REASON_LIMIT,
  settingKeys,
  type Api,
  type Handler,
  type SettingChange,
  type SettingKey,
  type Settings,
  type SettingValues,
} from "../api";
import { dollars, when, words } from "../format";
import { DemoControls } from "../components/DemoControls";
import { useFocusHeading } from "@undercover/web-core/useFocusHeading";

type Kind = "money" | "percent" | "whole";

interface FieldDef {
  label: string;
  kind: Kind;
  step: number;
  help: string;
}

const FIELDS: Record<SettingKey, FieldDef> = {
  approval_limit: {
    label: "Approval limit",
    kind: "money",
    step: 50,
    help: "Payouts over this wait for a senior's sign-off",
  },
  round_spend_limit: {
    label: "Improvement budget",
    kind: "money",
    step: 0.5,
    help: "The most one improvement round may spend",
  },
  accuracy_objective: {
    label: "Accuracy",
    kind: "percent",
    step: 1,
    help: "How often it must match a handler on test claims",
  },
  straight_through_objective: {
    label: "Decided alone",
    kind: "percent",
    step: 1,
    help: "Claims it should settle without a person",
  },
  agents_at_once: {
    label: "Claims worked at once",
    kind: "whole",
    step: 1,
    help: "Claims the agent works side by side",
  },
};

/** A stored value as the number typed in its field: a share is typed as a percentage. */
function typed(kind: Kind, value: number): number {
  return kind === "percent" ? Number((value * 100).toFixed(2)) : value;
}

/** A stored value as people read it: "A$1,000.00", "80%" or "5". */
export function shown(key: string, value: number): string {
  const kind = settingKeys.find((known) => known === key);
  if (!kind) return String(value);
  if (FIELDS[kind].kind === "money") return dollars(value);
  if (FIELDS[kind].kind === "percent") return `${String(typed("percent", value))}%`;
  return String(value);
}

/** A range as people read it at a glance: "A$100–A$5,000", "50–100%", "1–25". */
function rangeText(key: SettingKey, range: { min: number; max: number }): string {
  const one = (value: number) => shown(key, value).replace(/\.00$/, "");
  const low = one(range.min).replace(/%$/, "");
  return `${low}–${one(range.max)}`;
}

// The settings one senior handler changes, in two groups: the agent, then what the AI team is
// held to. The approval limit takes two people, so it has its own panel.
const GROUPS: { title: string; keys: SettingKey[] }[] = [
  { title: "The agent", keys: ["agents_at_once"] },
  {
    title: "AI targets",
    keys: ["accuracy_objective", "straight_through_objective", "round_spend_limit"],
  },
];

type Texts = Record<SettingKey, string>;

function textsOf(values: SettingValues): Texts {
  const texts = {} as Texts;
  for (const key of settingKeys) texts[key] = String(typed(FIELDS[key].kind, values[key]));
  return texts;
}

/** What was typed as the value the api takes, or why it can't be saved. */
export function read(
  key: SettingKey,
  text: string,
  range: { min: number; max: number },
): { value: number } | { problem: string } {
  const { kind } = FIELDS[key];
  const number = text.trim() === "" ? Number.NaN : Number(text);
  if (!Number.isFinite(number)) return { problem: "Enter a number." };
  if (kind === "whole" && !Number.isInteger(number)) return { problem: "Enter a whole number." };
  const value = kind === "percent" ? number / 100 : number;
  if (value < range.min || value > range.max) {
    return { problem: `Enter ${shown(key, range.min)} to ${shown(key, range.max)}.` };
  }
  return { value };
}

function Change({ change }: { change: SettingChange }) {
  const known = settingKeys.find((key) => key === change.key);
  return (
    <li>
      <p>
        <strong>{known ? FIELDS[known].label : words(change.key)}</strong>{" "}
        {change.old === null ? "set" : `changed from ${shown(change.key, change.old)}`} to{" "}
        {shown(change.key, change.new)}
      </p>
      <p className="muted small">
        {change.changed_by} · {when(change.changed_at)}
        {change.reason ? <> · &ldquo;{change.reason}&rdquo;</> : null}
      </p>
    </li>
  );
}

/** The approval limit, which takes two people: a handler proposes a new one, and a senior handler
 * approves or declines it. Until then the one in force stays. */
function ApprovalLimit({
  api,
  handler,
  settings,
  onChange,
}: {
  api: Api;
  handler: Handler;
  settings: Settings;
  onChange: (found: Settings) => void;
}) {
  const [text, setText] = useState("");
  const [reason, setReason] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const inFlight = useRef(false);
  const ids = useId();
  const senior = handler.can_approve_over_limit;
  const pending = settings.pending_limit;
  const range = settings.ranges.approval_limit;
  const result = read("approval_limit", text, range);
  const problem = text !== "" && "problem" in result ? result.problem : null;
  const value = "value" in result ? result.value : null;

  async function act(call: () => Promise<Settings>) {
    if (inFlight.current) return;
    inFlight.current = true;
    setBusy(true);
    setError(null);
    try {
      onChange(await call());
      setText("");
      setReason("");
    } catch (caught) {
      setError(caught instanceof ApiError ? caught.message : "That didn't work. Try again.");
      // Someone else got there first: show the limit and the proposal as they are now.
      if (caught instanceof ApiError && caught.status === 409) {
        await api.getSettings().then(onChange, () => undefined);
      }
    } finally {
      inFlight.current = false;
      setBusy(false);
    }
  }

  return (
    <section className="panel settings-card" aria-labelledby={`${ids}-limit`}>
      <div className="panel-head">
        <h2 id={`${ids}-limit`}>
          Approval limit: {shown("approval_limit", settings.values.approval_limit)}
        </h2>
        <p className="muted small">
          Payouts over this wait for a senior&apos;s sign-off. Changing it takes two people.
        </p>
      </div>
      <div role="status">
        {pending && (
          <p className="settings-note">
            <Clock size={15} strokeWidth={1.75} aria-hidden="true" />
            <span>
              <strong>{shown("approval_limit", pending.value)} proposed</strong> by{" "}
              {pending.proposed_by}, {when(pending.proposed_at)}
              {pending.reason ? <> · &ldquo;{pending.reason}&rdquo;</> : null}. Nothing changes
              until a senior handler approves it.
            </span>
          </p>
        )}
      </div>
      {pending && senior && (
        <div className="limit-actions">
          {pending.proposed_by_id !== handler.handler_id && (
            <button
              type="button"
              className="button"
              disabled={busy}
              onClick={() => void act(() => api.decideLimit(pending.value, true))}
            >
              <Check size={16} strokeWidth={1.75} aria-hidden="true" />
              Approve {shown("approval_limit", pending.value)}
            </button>
          )}
          <button
            type="button"
            className="button secondary"
            disabled={busy}
            onClick={() => void act(() => api.decideLimit(pending.value, false))}
          >
            Decline
          </button>
        </div>
      )}
      {!pending && senior && (
        <p className="muted small">A handler proposes a new limit, and you approve it here.</p>
      )}
      {!pending && !senior && (
        <form
          className="settings-save"
          noValidate
          onSubmit={(event) => {
            event.preventDefault();
            if (value !== null) void act(() => api.proposeLimit(value, reason.trim()));
          }}
        >
          <div className="settings-field">
            <label htmlFor={`${ids}-new`}>New limit</label>
            <span className="field-affix before">
              <span aria-hidden="true">A$</span>
              <input
                id={`${ids}-new`}
                type="number"
                inputMode="decimal"
                min={range.min}
                max={range.max}
                step={FIELDS.approval_limit.step}
                value={text}
                disabled={busy}
                aria-invalid={problem ? true : undefined}
                aria-describedby={`${ids}-range${problem ? ` ${ids}-problem` : ""}`}
                onChange={(event) => {
                  setText(event.target.value);
                }}
              />
            </span>
            {problem && (
              <p id={`${ids}-problem`} className="field-error">
                {problem}
              </p>
            )}
            <p id={`${ids}-range`} className="muted small">
              {rangeText("approval_limit", range)}
            </p>
          </div>
          <div className="settings-reason">
            <label htmlFor={`${ids}-why`}>
              Why this limit? <span className="muted">(optional)</span>
            </label>
            <input
              id={`${ids}-why`}
              value={reason}
              maxLength={SETTING_REASON_LIMIT}
              disabled={busy}
              onChange={(event) => {
                setReason(event.target.value);
              }}
            />
          </div>
          <button
            className="button"
            type="submit"
            disabled={busy || value === null || value === settings.values.approval_limit}
          >
            Propose
          </button>
        </form>
      )}
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
    </section>
  );
}

interface Props {
  api: Api;
  handler: Handler;
  /** After a reset of the demo: the header's switches load again. */
  onReset?: () => void;
}

/** The settings a senior handler changes, with the latest changes; read-only for everyone else. */
export function SettingsPage({ api, handler, onReset }: Props) {
  const [settings, setSettings] = useState<Settings | null>(null);
  const [texts, setTexts] = useState<Texts | null>(null);
  const [reason, setReason] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [saveError, setSaveError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);
  const [busy, setBusy] = useState(false);
  const [generation, setGeneration] = useState(0);
  const inFlight = useRef(false);
  const heading = useFocusHeading();
  const ids = useId();
  const senior = handler.can_approve_over_limit;

  const show = useCallback((found: Settings) => {
    setSettings(found);
    setTexts(textsOf(found.values));
  }, []);

  useEffect(() => {
    let live = true;
    api.getSettings().then(
      (found) => {
        if (!live) return;
        show(found);
        setError(null);
      },
      (caught: unknown) => {
        if (live) setError(caught instanceof Error ? caught.message : String(caught));
      },
    );
    return () => {
      live = false;
    };
  }, [api, generation, show]);

  const changes: Partial<SettingValues> = {};
  const problems: Partial<Record<SettingKey, string>> = {};
  if (settings && texts) {
    for (const key of GROUPS.flatMap((group) => group.keys)) {
      const result = read(key, texts[key], settings.ranges[key]);
      if ("problem" in result) problems[key] = result.problem;
      else if (result.value !== settings.values[key]) changes[key] = result.value;
    }
  }
  const ready = Object.keys(changes).length > 0 && Object.keys(problems).length === 0;

  async function save(event: SubmitEvent<HTMLFormElement>) {
    event.preventDefault();
    if (inFlight.current || !ready) return;
    inFlight.current = true;
    setBusy(true);
    setSaveError(null);
    setSaved(false);
    try {
      show(await api.saveSettings(changes, reason.trim()));
      setReason("");
      setSaved(true);
    } catch (caught) {
      setSaveError(
        caught instanceof ApiError ? caught.message : "Couldn't save the settings. Try again.",
      );
    } finally {
      inFlight.current = false;
      setBusy(false);
    }
  }

  return (
    <section aria-labelledby="settings-heading" className="page-in settings-page">
      <div className="page-head">
        <div>
          <p className="eyebrow">Handlers&apos; dashboard</p>
          <h1 id="settings-heading" ref={heading} tabIndex={-1}>
            Settings
          </h1>
        </div>
      </div>
      {error && (
        <p className="error" role="alert">
          {error}
          <button
            type="button"
            className="button secondary"
            onClick={() => {
              setError(null);
              setGeneration((value) => value + 1);
            }}
          >
            Try again
          </button>
        </p>
      )}
      {!settings && !error && (
        <>
          <p role="status" className="visually-hidden">
            Loading the settings…
          </p>
          <span className="skeleton skeleton-card" aria-hidden="true" />
        </>
      )}
      {settings && texts && (
        // The form beside its history and the reset, so the page fits a wide window.
        <div className="settings-cols">
          <div className="settings-side">
            {/* Only the settings: what's typed in the form below stays typed. */}
            <ApprovalLimit api={api} handler={handler} settings={settings} onChange={setSettings} />
            <form className="panel settings-card" noValidate onSubmit={(event) => void save(event)}>
              <div className="panel-head">
                <h2>Other limits and targets</h2>
                <p className="muted small">Each change is kept with who and why.</p>
              </div>
              {!senior && (
                <p className="settings-note">
                  <Lock size={15} strokeWidth={1.75} aria-hidden="true" />
                  Only a senior claims handler can change these.
                </p>
              )}
              {GROUPS.map((group) => (
                <fieldset key={group.title} className="settings-group">
                  <legend>{group.title}</legend>
                  <div className="settings-fields">
                    {group.keys.map((key) => {
                      const field = FIELDS[key];
                      const range = settings.ranges[key];
                      const problem = problems[key];
                      const affix =
                        field.kind === "money" ? "A$" : field.kind === "percent" ? "%" : "";
                      return (
                        <div key={key} className="settings-field">
                          <label htmlFor={`${ids}-${key}`}>{field.label}</label>
                          <span
                            className={`field-affix${affix === "A$" ? " before" : affix ? " after" : ""}`}
                          >
                            {affix === "A$" && <span aria-hidden="true">A$</span>}
                            <input
                              id={`${ids}-${key}`}
                              type="number"
                              inputMode="decimal"
                              min={typed(field.kind, range.min)}
                              max={typed(field.kind, range.max)}
                              step={field.step}
                              value={texts[key]}
                              disabled={!senior || busy}
                              aria-invalid={problem ? true : undefined}
                              aria-describedby={`${ids}-${key}-help${problem ? ` ${ids}-${key}-problem` : ""}`}
                              onChange={(event) => {
                                setTexts({ ...texts, [key]: event.target.value });
                                setSaved(false);
                              }}
                            />
                            {affix === "%" && <span aria-hidden="true">%</span>}
                          </span>
                          {problem && (
                            <p id={`${ids}-${key}-problem`} className="field-error">
                              {problem}
                            </p>
                          )}
                          <p id={`${ids}-${key}-help`} className="muted small">
                            {field.help}{" "}
                            <span className="settings-range">{rangeText(key, range)}</span>
                          </p>
                        </div>
                      );
                    })}
                  </div>
                </fieldset>
              ))}
              {senior && (
                <div className="settings-save">
                  <div className="settings-reason">
                    <label htmlFor={`${ids}-reason`}>
                      Why? <span className="muted">(optional)</span>
                    </label>
                    <input
                      id={`${ids}-reason`}
                      value={reason}
                      maxLength={SETTING_REASON_LIMIT}
                      disabled={busy}
                      onChange={(event) => {
                        setReason(event.target.value);
                      }}
                    />
                  </div>
                  <button className="button" type="submit" disabled={!ready || busy}>
                    <Save size={16} strokeWidth={1.75} aria-hidden="true" />
                    {busy ? "Saving…" : "Save changes"}
                  </button>
                </div>
              )}
              {saveError && (
                <p className="error" role="alert">
                  {saveError}
                </p>
              )}
              <p role="status" className="settings-saved">
                {saved && (
                  <span className="chip chip-good">
                    <Check size={13} strokeWidth={1.75} aria-hidden="true" />
                    Saved
                  </span>
                )}
              </p>
            </form>
          </div>
          <div className="settings-side">
            <section className="panel" aria-labelledby={`${ids}-changes`}>
              <div className="panel-head">
                <h2 id={`${ids}-changes`}>Recent changes</h2>
                <p className="muted small">Newest first.</p>
              </div>
              {settings.changes.length === 0 ? (
                <p className="muted settings-empty">
                  <span className="icon-tile" aria-hidden="true">
                    <History size={15} strokeWidth={1.75} />
                  </span>
                  {senior
                    ? "Nothing has been changed yet. Change a value and it's listed here with your name and reason."
                    : "Nothing has been changed yet. A senior handler's changes are listed here with their name and reason."}
                </p>
              ) : (
                <ol className="settings-changes">
                  {settings.changes.map((change, index) => (
                    <Change
                      key={`${change.key}-${change.changed_at}-${String(index)}`}
                      change={change}
                    />
                  ))}
                </ol>
              )}
            </section>
            {senior && onReset && <DemoControls api={api} onReset={onReset} />}
          </div>
        </div>
      )}
    </section>
  );
}

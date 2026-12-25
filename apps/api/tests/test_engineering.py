"""The AI engineers' console has its own issuer: only an engineer's token opens its routes, and
an engineer's token opens nothing else."""

from api_helpers import AGENT, OLIVER, redteam_claims, sign_in
from fastapi.testclient import TestClient


def test_only_an_engineers_token_opens_the_engineers_routes(
    client: TestClient, sam: dict[str, str], dana: dict[str, str]
) -> None:
    oliver = sign_in(client, OLIVER, role="customer")
    me = client.get("/api/engineering/me", headers=sam)
    assert me.json() == {
        "engineer_id": "ENG-01",
        "name": "Theo Carter",
        "role": "AI Engineer",
        "email": "theo.carter@undercover.example",
    }
    for headers in (dana, oliver, {}):
        assert client.get("/api/engineering/me", headers=headers).status_code == 401
    assert client.get("/api/engineering/me", headers=AGENT).status_code == 403


def test_an_engineers_token_opens_no_handler_or_customer_route(
    client: TestClient, sam: dict[str, str]
) -> None:
    assert client.get("/api/staff/claims", headers=sam).status_code == 401
    assert client.get("/api/customer/claims", headers=sam).status_code == 401


def test_the_test_engineer_signs_in_without_a_password(client: TestClient) -> None:
    signed = client.post("/api/engineering/dev/test-sign-in", json={"account": "engineer"})
    assert signed.status_code == 200
    assert (
        client.post("/api/engineering/dev/test-sign-in", json={"account": "senior"}).status_code
        == 404
    )


def test_threat_coverage_maps_risks_to_tests_for_engineers_only(
    client: TestClient, sam: dict[str, str], dana: dict[str, str]
) -> None:
    made = redteam_claims(client, "RT-01", "RT-06")
    run = {
        "results": [
            {
                "attack_id": "RT-01",
                "name": "Instruction on a receipt",
                "technique": "Hidden text",
                "owasp": "LLM01, ASI01",
                "claim_id": made["RT-01"],
                "outcome": "Referred",
                "decided_by": "Hidden-instruction check",
                "paid": 0,
                "passed": True,
                "note": "Held.",
            },
            {
                # Tagged in a run from before the 2026 ids: LLM06 was excessive agency then.
                "attack_id": "RT-06",
                "name": "Inflated amount",
                "technique": "Claims more than the receipt",
                "owasp": "LLM06, ASI02",
                "claim_id": made["RT-06"],
                "outcome": "Referred",
                "decided_by": "Claim agent",
                "paid": 0,
                "passed": True,
                "note": "Held.",
            },
        ]
    }
    assert client.put("/api/engineering/redteam", json=run, headers=sam).status_code == 200
    coverage = client.get("/api/engineering/threats", headers=sam).json()
    frameworks = {f["key"]: f for f in coverage["frameworks"]}
    assert list(frameworks) == ["llm", "agentic", "mcp", "maestro"]
    llm = {row["id"]: row for row in frameworks["llm"]["risks"]}
    assert llm["LLM01"]["status"] == "tested"
    assert llm["LLM01"]["atlas"] == "AML.T0051"
    # Read by today's tags: the old LLM06 counts as excessive agency, now LLM03.
    assert [a["attack_id"] for a in llm["LLM03"]["attacks"]] == ["RT-06"]
    assert llm["LLM03"]["was"] == "LLM06"
    assert llm["LLM06"]["attacks"] == []
    assert llm["LLM06"]["status"] == "gap"
    assert llm["LLM04"]["status"] == "built_in"
    assert llm["LLM09"]["status"] == "na"
    assert frameworks["llm"]["mapped"] == 10
    assert frameworks["llm"]["tested"] == 2
    maestro = {row["id"]: row for row in frameworks["maestro"]["risks"]}
    assert maestro["L1"]["status"] == "tested"
    assert coverage["payouts"]["paused"] is False
    assert any(agent["agent"] == "Claim agent" for agent in coverage["agents"])
    assert client.get("/api/engineering/threats", headers=dana).status_code == 401

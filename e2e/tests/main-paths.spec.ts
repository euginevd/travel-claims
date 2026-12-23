import path from "node:path";
import { fileURLToPath } from "node:url";
import {
  expect,
  test,
  type APIRequestContext,
  type Page,
} from "@playwright/test";
import { DASHBOARD, PORTAL } from "../playwright.config";

// The main paths through the browser: a referral decided and a held payout signed off, with the
// test playing the agent through the api's agent routes and its service key (@agent-api: the
// Compose stack publishes the api's port, kind doesn't); the agent switch; and a claim made by
// chat, which talks to Wattle (@model). None but the last calls a model, so the rest run in CI.
// Run against a fresh stack: npm run stack:down, then npm run stack.
const API = process.env.E2E_API ?? "http://127.0.0.1:8100";
// CI's throwaway key; from `npm run stack`, set E2E_AGENT_KEY to the .env's UNDERCOVER_API_KEY.
const AGENT_KEY =
  process.env.E2E_AGENT_KEY ?? "e2e-only-key-for-a-throwaway-stack-000";

async function asAgent(
  request: APIRequestContext,
  claim: string,
  step: string,
  data: object,
) {
  const answer = await request.post(
    `${API}/api/agent/claims/${claim}/${step}`,
    {
      headers: { "X-API-Key": AGENT_KEY },
      data,
    },
  );
  expect(
    answer.ok(),
    `${step} on ${claim}: ${await answer.text()}`,
  ).toBeTruthy();
  return (await answer.json()) as { payout?: number };
}

const REASON = {
  section: "Policy wording section 10",
  reason: "The receipts support the claim under the plan's limits.",
  maker: "claim_agent",
};

async function openClaim(page: Page, first: "Dana" | "Marcus", claim: string) {
  await page.goto(DASHBOARD);
  const name = first === "Dana" ? "Dana Whitfield" : "Marcus Oyelaran";
  await page.getByText(name, { exact: true }).first().click();
  await page.getByRole("button", { name: `Continue as ${first}` }).click();
  await expect(
    page.getByRole("heading", { level: 1, name: new RegExp(first) }),
  ).toBeVisible();
  await page.goto(`${DASHBOARD}/#/claims/${claim}`);
  await expect(page.getByText(claim).first()).toBeVisible();
}

test("a handler decides a claim the agent referred @agent-api", async ({
  page,
  request,
}) => {
  const claim = "CLM-1001";
  const thread = `e2e-${claim}`;
  await asAgent(request, claim, "start", { thread_id: thread });
  await asAgent(request, claim, "decision", {
    thread_id: thread,
    decision: "refer",
    payout: 0,
    ...REASON,
  });

  await openClaim(page, "Marcus", claim);
  await page.getByRole("button", { name: /^Approve/ }).click();
  await page.getByLabel("Amount to pay (Australian dollars)").fill("150");
  await page.getByLabel("Note for the record").fill("Receipt checked");
  await expect(page.getByText(/This pays A\$150\.00 to /)).toBeVisible();
  await page.getByRole("button", { name: "Confirm decision" }).click();
  await expect(
    page.getByRole("status").filter({ hasText: "Decided and paid A$150.00." }),
  ).toBeVisible();
  await expect(page.getByText("Decided by Marcus Oyelaran")).toBeVisible();
});

test("a senior handler signs off a payout held over the limit @agent-api", async ({
  page,
  request,
}) => {
  const claim = "CLM-1003";
  const thread = `e2e-${claim}`;
  await asAgent(request, claim, "start", { thread_id: thread });
  const worked = await asAgent(request, claim, "payout", {
    benefit: "emergency_medical",
    lines: [
      {
        description: "Covered costs",
        amount: 3800,
        quantity: 1,
        kind: "expense",
        nights: 0,
        hours: 0,
      },
    ],
    paid_by_others: 0,
  });
  await asAgent(request, claim, "decision", {
    thread_id: thread,
    decision: "approve",
    payout: worked.payout,
    ...REASON,
  });

  await openClaim(page, "Dana", claim);
  await page.getByRole("button", { name: /^Sign off and pay/ }).click();
  const confirm = page.getByRole("dialog", { name: /^Sign off and pay/ });
  await expect(confirm.getByText("Dana Whitfield")).toBeVisible();
  await confirm.getByRole("button", { name: /^Pay A\$/ }).click();
  await expect(
    page.getByRole("button", { name: /^Sign off and pay/ }),
  ).toBeHidden();
  await expect(
    page
      .getByRole("status")
      .filter({ hasText: "Signed off and paid A$3,750.00." }),
  ).toBeVisible();
});

test("a senior handler turns the agent on and off, each with a reason", async ({
  page,
}) => {
  await page.goto(DASHBOARD);
  await page.getByRole("button", { name: /Continue as Dana/ }).click();
  const toggle = (on: boolean) =>
    page.getByRole("button", {
      name: on
        ? "Agent on. Turn the agent off"
        : "Agent off. Turn the agent on",
    });

  await toggle(false).click();
  const turnOn = page.getByRole("dialog", { name: "Turn the agent on?" });
  await turnOn.getByRole("textbox").fill("Starting the browser test");
  await turnOn.getByRole("button", { name: "Turn the agent on" }).click();
  await expect(toggle(true)).toBeVisible();

  await toggle(true).click();
  const turnOff = page.getByRole("dialog", { name: "Turn the agent off?" });
  await turnOff.getByRole("textbox").fill("Browser test done");
  await turnOff.getByRole("button", { name: "Turn the agent off" }).click();
  await expect(toggle(false)).toBeVisible();
});

// About 5 cents of Claude: Wattle asks for what's missing, then drafts the claim to send.
const RECEIPTS = path.resolve(
  path.dirname(fileURLToPath(import.meta.url)),
  "../../data/sample-receipts",
);

test("a customer makes a claim by chat @model", async ({ page }) => {
  test.setTimeout(240_000);
  await page.goto(PORTAL);
  await page.getByRole("button", { name: /Use test account/ }).click();
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  const box = page.getByRole("textbox").last();
  const settle = async () => {
    await expect(
      page.getByText(
        /Looking into it|Putting your claim together|Reading|Thinking|Checking/,
      ),
    ).toHaveCount(0, { timeout: 90_000 });
  };
  const say = async (text: string) => {
    await box.fill(text);
    await page.keyboard.press("Enter");
    await settle();
  };
  await say(
    "My bag didn't arrive when I flew into Queenstown on 5 November. I had to buy clothes and toiletries until it turned up two days later.",
  );
  let attached = false;
  for (let turn = 0; turn < 12; turn++) {
    const send = page.getByRole("button", { name: /^Send claim$/ });
    if (await send.count()) {
      await send.click();
      await settle();
      await expect(page.getByText(/CLM-\d+/).first()).toBeVisible();
      return;
    }
    const last = (await page.locator("main").innerText()).slice(-300);
    if (
      !attached &&
      /receipt|Add photos or files|Snap them|upload/i.test(last)
    ) {
      attached = true;
      await page
        .locator('input[type="file"]')
        .first()
        .setInputFiles([
          `${RECEIPTS}/05-queenstown-clothes-bag-delayed.png`,
          `${RECEIPTS}/06-queenstown-airline-delay-report.png`,
        ]);
      await settle();
      const add = page.getByRole("button", { name: /^(Add|Send these|Done)$/ });
      if (await add.count()) {
        await add.first().click();
        await settle();
      }
    } else if (/When was it late\?/.test(last)) {
      await say("On my flight into Queenstown");
    } else if (/Where were you when it happened\?/.test(last)) {
      await say("Queenstown Airport");
    } else if (/already pay|reimburse|paid you|refund/.test(last)) {
      await say("No, nothing.");
    } else {
      const yes = page.getByRole("button", {
        name: /^(Looks right|Yes, that's right|Yes)/,
      });
      expect(await yes.count(), `Wattle's last words: ${last}`).toBeGreaterThan(
        0,
      );
      await yes.first().click();
      await settle();
    }
  }
  throw new Error("Wattle never offered to send the claim");
});

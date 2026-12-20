import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { createApi, type Settings } from "../api";
import { DANA, fakeFetch, MARCUS } from "../testing";
import { read, SettingsPage, shown } from "./SettingsPage";

const SETTINGS: Settings = {
  values: {
    approval_limit: 1000,
    round_spend_limit: 2,
    accuracy_objective: 0.8,
    straight_through_objective: 0.7,
    agents_at_once: 5,
  },
  ranges: {
    approval_limit: { min: 100, max: 5000 },
    round_spend_limit: { min: 0.5, max: 10 },
    accuracy_objective: { min: 0.5, max: 1 },
    straight_through_objective: { min: 0, max: 1 },
    agents_at_once: { min: 1, max: 25 },
  },
  changes: [],
  pending_limit: null,
};

const CHANGE = {
  key: "round_spend_limit",
  old: 2,
  new: 3,
  changed_by: "Dana Whitfield",
  changed_at: "2026-11-11T01:00:00+00:00",
  reason: "Quarterly review",
};

test("a senior handler saves only what changed, with the reason, and sees it listed", async () => {
  const user = userEvent.setup();
  const fetchFn = fakeFetch({
    "GET /api/staff/settings": () => [200, SETTINGS],
    "PUT /api/staff/settings": () => [
      200,
      { ...SETTINGS, values: { ...SETTINGS.values, round_spend_limit: 3 }, changes: [CHANGE] },
    ],
  });
  render(<SettingsPage api={createApi(fetchFn, () => "t")} handler={DANA} />);
  const limit = await screen.findByLabelText(/Improvement budget/);
  const save = screen.getByRole("button", { name: "Save changes" });
  expect(save).toBeDisabled();
  expect(screen.getByText(/Nothing has been changed yet/)).toBeInTheDocument();

  await user.clear(limit);
  await user.type(limit, "90");
  expect(screen.getByText("Enter A$0.50 to A$10.00.")).toBeInTheDocument();
  expect(save).toBeDisabled();

  await user.clear(limit);
  await user.type(limit, "3");
  await user.type(screen.getByLabelText(/^Why\?/), "Quarterly review");
  await user.click(save);
  expect(await screen.findByText("Saved")).toBeInTheDocument();
  expect(fetchFn.calls.find((call) => call.method === "PUT")?.body).toEqual({
    round_spend_limit: 3,
    reason: "Quarterly review",
  });
  expect(screen.getByText(/changed from A\$2.00 to A\$3.00/)).toBeInTheDocument();
  expect(screen.getByText(/Dana Whitfield · .*Quarterly review/)).toBeInTheDocument();
  expect(save).toBeDisabled();
});

test("a handler who isn't senior reads the settings and is told why they can't change them", async () => {
  const fetchFn = fakeFetch({ "GET /api/staff/settings": () => [200, SETTINGS] });
  render(<SettingsPage api={createApi(fetchFn, () => "t")} handler={MARCUS} />);
  expect(await screen.findByLabelText(/^Accuracy/)).toBeDisabled();
  expect(screen.getByLabelText(/^Accuracy/)).toHaveValue(80);
  expect(screen.getByText(/Only a senior claims handler can change these/)).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: "Save changes" })).not.toBeInTheDocument();
});

const PENDING = {
  value: 1500,
  proposed_by: "Marcus Oyelaran",
  proposed_by_id: "HND-02",
  proposed_at: "2026-11-11T01:00:00+00:00",
  reason: "Quarterly review",
};

test("a handler proposes a new approval limit, which changes nothing and can't be approved by them", async () => {
  const user = userEvent.setup();
  const fetchFn = fakeFetch({
    "GET /api/staff/settings": () => [200, SETTINGS],
    "POST /api/staff/settings/approval-limit": () => [200, { ...SETTINGS, pending_limit: PENDING }],
  });
  render(<SettingsPage api={createApi(fetchFn, () => "t")} handler={MARCUS} />);
  const limit = await screen.findByLabelText("New limit");
  const propose = screen.getByRole("button", { name: "Propose" });
  expect(propose).toBeDisabled();
  await user.type(limit, "9000");
  expect(screen.getByText("Enter A$100.00 to A$5,000.00.")).toBeInTheDocument();
  await user.clear(limit);
  await user.type(limit, "1500");
  await user.type(screen.getByLabelText(/^Why this limit/), "Quarterly review");
  await user.click(propose);
  expect(await screen.findByText("A$1,500.00 proposed")).toBeInTheDocument();
  expect(fetchFn.calls.find((call) => call.method === "POST")?.body).toEqual({
    value: 1500,
    reason: "Quarterly review",
  });
  expect(screen.getByRole("heading", { name: "Approval limit: A$1,000.00" })).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: /Approve/ })).not.toBeInTheDocument();
});

test("a senior handler approves or declines what a handler proposed, and can't set the limit alone", async () => {
  const user = userEvent.setup();
  let refused = true;
  const fetchFn = fakeFetch({
    "GET /api/staff/settings": () => [200, { ...SETTINGS, pending_limit: PENDING }],
    "POST /api/staff/settings/approval-limit/decline": () => [409, { detail: "Look again" }],
    "POST /api/staff/settings/approval-limit/approve": () => {
      refused = false;
      return [200, { ...SETTINGS, values: { ...SETTINGS.values, approval_limit: 1500 } }];
    },
  });
  render(<SettingsPage api={createApi(fetchFn, () => "t")} handler={DANA} />);
  expect(await screen.findByText("A$1,500.00 proposed")).toBeInTheDocument();
  expect(screen.queryByLabelText("New limit")).not.toBeInTheDocument();
  const budget = screen.getByLabelText(/Improvement budget/);
  await user.clear(budget);
  await user.type(budget, "3");
  await user.click(screen.getByRole("button", { name: "Decline" }));
  expect(await screen.findByRole("alert")).toHaveTextContent("Look again");
  expect(refused).toBe(true);
  // Refused because it changed: the settings are read again.
  await waitFor(() => {
    expect(fetchFn.calls.filter((call) => call.method === "GET")).toHaveLength(2);
  });
  await user.click(screen.getByRole("button", { name: "Approve A$1,500.00" }));
  expect(
    await screen.findByRole("heading", { name: "Approval limit: A$1,500.00" }),
  ).toBeInTheDocument();
  expect(fetchFn.calls.at(-1)?.body).toEqual({ value: 1500 });
  expect(screen.getByLabelText(/Improvement budget/)).toHaveValue(3);
  expect(
    screen.getByText(/A handler proposes a new limit, and you approve it/),
  ).toBeInTheDocument();
});

test("a senior handler's own proposal waits for someone else", async () => {
  const own = { ...PENDING, proposed_by: "Dana Whitfield", proposed_by_id: "HND-01" };
  const fetchFn = fakeFetch({
    "GET /api/staff/settings": () => [200, { ...SETTINGS, pending_limit: own }],
  });
  render(<SettingsPage api={createApi(fetchFn, () => "t")} handler={DANA} />);
  expect(await screen.findByRole("button", { name: "Decline" })).toBeInTheDocument();
  expect(screen.queryByRole("button", { name: /Approve/ })).not.toBeInTheDocument();
});

test("settings that can't be loaded say so, with a way to try again", async () => {
  const user = userEvent.setup();
  let failing = true;
  const fetchFn = fakeFetch({
    "GET /api/staff/settings": () =>
      failing ? [500, { detail: "Database down" }] : [200, SETTINGS],
  });
  render(<SettingsPage api={createApi(fetchFn, () => "t")} handler={DANA} />);
  expect(await screen.findByRole("alert")).toHaveTextContent("Database down");
  failing = false;
  await user.click(screen.getByRole("button", { name: "Try again" }));
  expect(await screen.findByLabelText(/Improvement budget/)).toHaveValue(2);
});

test("a percentage is typed as one and sent as a share", () => {
  expect(read("accuracy_objective", "85", SETTINGS.ranges.accuracy_objective)).toEqual({
    value: 0.85,
  });
  expect(read("accuracy_objective", "40", SETTINGS.ranges.accuracy_objective)).toEqual({
    problem: "Enter 50% to 100%.",
  });
  expect(read("agents_at_once", "2.5", SETTINGS.ranges.agents_at_once)).toEqual({
    problem: "Enter a whole number.",
  });
  expect(read("approval_limit", "", SETTINGS.ranges.approval_limit)).toEqual({
    problem: "Enter a number.",
  });
  expect(shown("straight_through_objective", 0.7)).toBe("70%");
});

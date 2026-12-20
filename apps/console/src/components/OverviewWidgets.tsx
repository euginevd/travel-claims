// The Overview's widgets, as Langfuse's home is built from them: live work, quality, spend and
// guardrails as figures with their trend, and the alerts.
// Each loads on its own and stays quiet if it can't: the page's own error is the alert.
import { useEffect, useState } from "react";
import type { Alert, Api, Budget, Detections, Live, WeekFigures } from "../api";
import { dollars } from "../format";
import {
  AUDIT_HREF,
  BUDGETS_HREF,
  DETECTIONS_HREF,
  LIVE_HREF,
  OVERVIEW_HREF,
  SCOREBOARD_HREF,
} from "../useHashRoute";
import { Meter, Sparkline } from "./Charts";
import { Widget } from "./Widget";

/** Load once (or every `every` ms), quietly: null until it answers, null if it fails. */
function useQuiet<T>(load: () => Promise<T>, every?: number): T | null {
  const [found, setFound] = useState<T | null>(null);
  useEffect(() => {
    let live = true;
    const get = () => {
      load().then(
        (value) => {
          if (live) setFound(value);
        },
        () => undefined,
      );
    };
    get();
    const timer = every ? window.setInterval(get, every) : undefined;
    return () => {
      live = false;
      window.clearInterval(timer);
    };
  }, [load, every]);
  return found;
}

const pct = (share: number | null | undefined) =>
  share === null || share === undefined ? "—" : `${String(Math.round(share * 100))}%`;

/** What the agent did for customers this week, in one small box: the claims it handled, what it
 * paid without a person, and what it left for one. */
export function WeekBox({ api }: { api: Api }) {
  const [load] = useState(() => () => api.getWeek());
  const week: WeekFigures | null = useQuiet(load, 30_000);
  if (!week) return null;
  const paid = `${String(week.auto_paid)} ${week.auto_paid === 1 ? "claim" : "claims"}`;
  return (
    <section className="week-box" aria-labelledby="week-heading">
      <h2 id="week-heading">The agent, last 7 days</h2>
      <dl>
        <div>
          <dt>Claims handled</dt>
          <dd>{week.decided_by_agent}</dd>
        </div>
        <div>
          <dt>Paid on its own</dt>
          <dd>
            {dollars(week.auto_paid_total)} <small className="muted">{paid}</small>
          </dd>
        </div>
        <div>
          <dt>Referred to a person</dt>
          <dd>{week.need_a_handler}</dd>
        </div>
      </dl>
    </section>
  );
}

/** Four figures across: work, quality, spend and guardrails, each with its trend or meter. */
export function KpiRow({ api }: { api: Api }) {
  const [loadLive] = useState(() => () => api.getLive(14));
  const [loadBudget] = useState(() => () => api.getBudget());
  const [loadDetections] = useState(() => () => api.getDetections(14));
  const live: Live | null = useQuiet(loadLive);
  const budget: Budget | null = useQuiet(loadBudget, 30_000);
  const detections: Detections | null = useQuiet(loadDetections);
  const series = live?.series ?? [];
  const hits = detections
    ? Object.values(detections.counts).reduce((sum, count) => sum + count, 0)
    : null;
  return (
    <ul className="widgets" aria-label="Key figures">
      <li>
        <Widget
          label="Claims worked"
          value={live ? String(live.totals.decided) : "—"}
          sub="Live claims decided, last 14 days"
          href={LIVE_HREF}
        >
          <Sparkline values={series.map((day) => day.decided)} label="Claims decided a day" />
        </Widget>
      </li>
      <li>
        <Widget
          label="Decided without a person"
          value={pct(live?.totals.straight_through_share)}
          sub="Target 70%, last 14 days"
          href={LIVE_HREF}
        >
          <Sparkline
            values={series.map((day) => (day.decided ? day.straight_through / day.decided : 0))}
            label="Share decided without a person, a day"
          />
        </Widget>
      </li>
      <li>
        <Widget
          label="Spend today"
          value={budget ? `A$${budget.spent_today.toFixed(2)}` : "—"}
          sub={budget ? `of the A$${budget.limit.toFixed(2)} daily budget` : "Daily budget"}
          href={BUDGETS_HREF}
        >
          {budget && <Meter value={Math.min(1, budget.share)} tone="spend" />}
        </Widget>
      </li>
      <li>
        <Widget
          label="Guardrail hits"
          value={hits === null ? "—" : String(hits)}
          sub={
            detections?.red_teamed
              ? "On real claims, 14 days · red-teamed"
              : "On real claims, 14 days · not red-teamed yet"
          }
          href={DETECTIONS_HREF}
        />
      </li>
    </ul>
  );
}

const ALERT_LINKS: Record<string, string> = {
  overview: OVERVIEW_HREF,
  budgets: BUDGETS_HREF,
  guardrails: DETECTIONS_HREF,
  scoreboard: SCOREBOARD_HREF,
  audit: AUDIT_HREF,
  live: LIVE_HREF,
};

/** The alerts the bell holds, listed: what needs an engineer now. */
export function AlertsList({ api, onCount }: { api: Api; onCount?: (count: number) => void }) {
  const [load] = useState(() => () => api.getAlerts());
  const alerts: Alert[] | null = useQuiet(load, 30_000);
  // The page counts these with its own items, so the fold's number matches what it lists.
  const count = alerts?.length ?? 0;
  useEffect(() => {
    onCount?.(count);
  }, [count, onCount]);
  if (!alerts || alerts.length === 0) return null;
  return (
    <ul className="attention">
      {alerts.map((alert) => (
        <li key={alert.text}>
          <span className={alert.severity === "high" ? "chip chip-bad" : "chip chip-warn"}>
            {alert.severity === "high" ? "Now" : "Soon"}
          </span>
          <span>{alert.text}</span>
          <a className="stage-link small" href={ALERT_LINKS[alert.link] ?? OVERVIEW_HREF}>
            Open
          </a>
        </li>
      ))}
    </ul>
  );
}

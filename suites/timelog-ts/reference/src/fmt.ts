/** Human-readable output. Every duration shown to people is formatted here. */
import type { Entry, Timer } from "./model.ts";

/** 90 -> "1h 30m", 65 -> "1h 05m", 120 -> "2h", 45 -> "45m". */
export function formatDuration(minutes: number): string {
  const hours = Math.floor(minutes / 60);
  const rest = minutes % 60;
  if (!hours) return `${rest}m`;
  if (!rest) return `${hours}h`;
  return `${hours}h ${String(rest).padStart(2, "0")}m`;
}

export function formatLine(e: Entry): string {
  const note = e.note ? `  ${e.note}` : "";
  return `${e.id}  ${e.on}  ${formatDuration(e.minutes).padStart(7)}  ${e.project}${note}`;
}

export function formatTimer(t: Timer): string {
  const note = t.note ? `  ${t.note}` : "";
  const pad = (n: number) => String(n).padStart(2, "0");
  const s = t.started;
  const when = `${s.getFullYear()}-${pad(s.getMonth() + 1)}-${pad(s.getDate())} ${pad(s.getHours())}:${pad(s.getMinutes())}`;
  return `${t.id}  ${when}  running  ${t.project}${note}`;
}

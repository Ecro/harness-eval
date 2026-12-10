/** Human-readable output. Every duration shown to people is formatted here. */
import type { Entry } from "./model.ts";

export function formatDuration(minutes: number): string {
  const hours = Math.floor(minutes / 60);
  const rest = minutes % 60;
  return `${hours}:${String(rest).padStart(2, "0")}`;
}

export function formatLine(e: Entry): string {
  const note = e.note ? `  ${e.note}` : "";
  return `${e.id}  ${e.on}  ${formatDuration(e.minutes).padStart(7)}  ${e.project}${note}`;
}

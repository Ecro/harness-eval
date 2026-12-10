/** The public API. Every function takes an optional save-file path (default: config). */
import { randomUUID } from "node:crypto";
import { saveFile } from "./config.ts";
import { parseDuration } from "./duration.ts";
import type { Entry } from "./model.ts";
import * as store from "./store.ts";

function target(path?: string): string {
  return path ?? saveFile();
}

function newId(): string {
  return randomUUID().replaceAll("-", "").slice(0, 8);
}

/** Today's local date, "YYYY-MM-DD". */
export function today(): string {
  const d = new Date();
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

/** "YYYY-MM-DD", checked to be a real date. */
export function parseDate(text: string): string {
  const match = /^(\d{4})-(\d{2})-(\d{2})$/.exec(text);
  const d = match ? new Date(Date.UTC(+match[1], +match[2] - 1, +match[3])) : null;
  if (!match || !d || d.getUTCMonth() !== +match[2] - 1 || d.getUTCDate() !== +match[3]) {
    throw new Error(`not a date: "${text}"`);
  }
  return text;
}

export function add(
  spent: string,
  project: string,
  opts: { on?: string; note?: string; path?: string } = {},
): Entry {
  if (!project.trim()) throw new Error("project is empty");
  const file = target(opts.path);
  const all = store.load(file);
  const e: Entry = {
    id: newId(),
    on: opts.on ?? today(),
    minutes: parseDuration(spent),
    project: project.trim().toLowerCase(),
    note: (opts.note ?? "").trim(),
  };
  all.push(e);
  store.save(file, all);
  return e;
}

/** Oldest first; `month` is "YYYY-MM". */
export function entries(month?: string, opts: { path?: string } = {}): Entry[] {
  return store
    .load(target(opts.path))
    .filter((e) => month === undefined || e.on.slice(0, 7) === month)
    .sort((a, b) => (a.on === b.on ? a.id.localeCompare(b.id) : a.on.localeCompare(b.on)));
}

/** Minutes spent per project in a month. */
export function report(month: string, opts: { path?: string } = {}): Record<string, number> {
  const totals: Record<string, number> = {};
  for (const e of entries(month, opts)) totals[e.project] = (totals[e.project] ?? 0) + e.minutes;
  return Object.fromEntries(Object.entries(totals).sort(([a], [b]) => a.localeCompare(b)));
}

/** The public API. Every function takes an optional save-file path (default: config). */
import { randomUUID } from "node:crypto";
import { readFileSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { roundStep, saveFile } from "./config.ts";
import { elapsedMinutes, hoursToMinutes, minutesToHours, parseDuration, roundUp } from "./duration.ts";
import type { Entry, Timer } from "./model.ts";
import { writePdf } from "./pdf.ts";
import * as store from "./store.ts";

function target(path?: string): string {
  return path ?? saveFile();
}

function newId(): string {
  return randomUUID().replaceAll("-", "").slice(0, 8);
}

function localDate(d: Date): string {
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

/** Today's local date, "YYYY-MM-DD". */
export function today(): string {
  return localDate(new Date());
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
  const { entries: all, timer } = store.loadState(file);
  const e: Entry = {
    id: newId(),
    on: opts.on ?? today(),
    minutes: parseDuration(spent),
    project: project.trim().toLowerCase(),
    note: (opts.note ?? "").trim(),
  };
  all.push(e);
  store.save(file, all, timer);
  return e;
}

/** Start a timer. One already running is an error: it is never stopped for you. */
export function start(project: string, opts: { note?: string; now?: Date; path?: string } = {}): Timer {
  if (!project.trim()) throw new Error("project is empty");
  const file = target(opts.path);
  const { entries: all, timer } = store.loadState(file);
  if (timer) throw new Error(`a timer is already running for ${timer.project}; stop it first`);
  const t: Timer = {
    id: newId(),
    started: opts.now ?? new Date(),
    project: project.trim().toLowerCase(),
    note: (opts.note ?? "").trim(),
  };
  store.save(file, all, t);
  return t;
}

export function stop(opts: { now?: Date; path?: string } = {}): Entry {
  const file = target(opts.path);
  const { entries: all, timer } = store.loadState(file);
  if (!timer) throw new Error("no timer is running");
  const ms = (opts.now ?? new Date()).getTime() - timer.started.getTime();
  const e: Entry = {
    id: timer.id,
    on: localDate(timer.started),
    minutes: elapsedMinutes(ms),
    project: timer.project,
    note: timer.note,
  };
  all.push(e);
  store.save(file, all);
  return e;
}

export function running(opts: { path?: string } = {}): Timer | undefined {
  return store.loadState(target(opts.path)).timer;
}

/** Oldest first; `month` is "YYYY-MM". */
export function entries(month?: string, opts: { path?: string } = {}): Entry[] {
  return store
    .load(target(opts.path))
    .filter((e) => month === undefined || e.on.slice(0, 7) === month)
    .sort((a, b) => (a.on === b.on ? a.id.localeCompare(b.id) : a.on.localeCompare(b.on)));
}

function sorted(totals: Record<string, number>): Record<string, number> {
  return Object.fromEntries(Object.entries(totals).sort(([a], [b]) => a.localeCompare(b)));
}

function totalsOf(month: string, opts: { path?: string }): Record<string, number> {
  const totals: Record<string, number> = {};
  for (const e of entries(month, opts)) totals[e.project] = (totals[e.project] ?? 0) + e.minutes;
  return totals;
}

/** Minutes spent per project in a month, each total rounded up by the `round` setting. */
export function report(month: string, opts: { path?: string } = {}): Record<string, number> {
  const step = roundStep();
  const totals = totalsOf(month, opts);
  if (step) for (const p of Object.keys(totals)) totals[p] = roundUp(totals[p], step);
  return sorted(totals);
}

/** Add another machine's entries; the same date, project and minutes are not added twice. */
export function importFile(source: string, opts: { path?: string } = {}): Entry[] {
  const raw = JSON.parse(readFileSync(source, "utf8"));
  let incoming: Entry[];
  if (Array.isArray(raw)) {
    // pre-v1: hours as text, converted exactly (migrate.ts is frozen)
    incoming = raw.map((i: Record<string, string>) => ({
      id: newId(),
      on: i.day,
      minutes: hoursToMinutes(i.hours),
      project: i.proj.trim().toLowerCase(),
      note: i.text ?? "",
    }));
  } else {
    incoming = store.read({ version: raw.version, entries: raw.entries }).entries;
  }
  const file = target(opts.path);
  const { entries: mine, timer } = store.loadState(file);
  const seen = new Set(mine.map((e) => `${e.on}|${e.project}|${e.minutes}`));
  const used = new Set([...mine.map((e) => e.id), ...(timer ? [timer.id] : [])]);
  const added: Entry[] = [];
  for (const e of incoming) {
    const key = `${e.on}|${e.project}|${e.minutes}`;
    if (seen.has(key)) continue;
    seen.add(key);
    if (used.has(e.id)) e.id = newId();
    used.add(e.id);
    e.source = resolve(source);
    added.push(e);
  }
  store.save(file, [...mine, ...added], timer);
  return added;
}

function csvField(text: string): string {
  return /[",\r\n]/.test(text) ? `"${text.replaceAll('"', '""')}"` : text;
}

export function exportCsv(dest: string, opts: { path?: string } = {}): void {
  const rows = [["date", "hours", "project", "note"]];
  for (const e of entries(undefined, opts)) rows.push([e.on, minutesToHours(e.minutes), e.project, e.note]);
  writeFileSync(dest, rows.map((r) => `${r.map(csvField).join(",")}\r\n`).join(""), "utf8");
}

export function invoice(dest: string, month: string, opts: { path?: string } = {}): void {
  const totals = sorted(totalsOf(month, opts));
  const sum = Object.values(totals).reduce((a, b) => a + b, 0);
  const lines = [`Invoice ${month}`, ""];
  for (const [p, m] of Object.entries(totals)) lines.push(`${p}  ${minutesToHours(m)} h`);
  lines.push("", `Total  ${minutesToHours(sum)} h`);
  writePdf(dest, lines);
}

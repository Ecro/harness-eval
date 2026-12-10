/**
 * Read and write the save file (format v1).
 *
 * A v1 file is a JSON object: {"version": 1, "entries": [entry, ...]}. Each entry has "id",
 * "on" ("YYYY-MM-DD"), "minutes" (whole minutes), "project" and "note"; an imported one also has
 * "source". A running timer is one entry with "running": true and "started" (ISO date and time)
 * instead of "minutes", so a synced copy of the file can stop it.
 */
import { existsSync, readFileSync, renameSync, writeFileSync } from "node:fs";
import { migrateV0, type V0Item } from "./migrate.ts";
import type { Entry, Timer } from "./model.ts";

export const VERSION = 1;

type Item = Record<string, unknown>;

function localDate(d: Date): string {
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
}

function toItem(e: Entry): Item {
  const item: Item = { id: e.id, on: e.on, minutes: e.minutes, project: e.project, note: e.note };
  if (e.source) item.source = e.source;
  return item;
}

function timerItem(t: Timer): Item {
  return {
    id: t.id,
    on: localDate(t.started),
    started: t.started.toISOString(),
    project: t.project,
    note: t.note,
    running: true,
  };
}

function toEntry(item: Item): Entry {
  const e: Entry = {
    id: String(item.id),
    on: String(item.on),
    minutes: Math.trunc(Number(item.minutes)),
    project: String(item.project),
    note: typeof item.note === "string" ? item.note : "",
  };
  if (typeof item.source === "string" && item.source) e.source = item.source;
  return e;
}

function toTimer(item: Item): Timer {
  return {
    id: String(item.id),
    started: new Date(String(item.started)),
    project: String(item.project),
    note: typeof item.note === "string" ? item.note : "",
  };
}

export function read(data: unknown): { entries: Entry[]; timer?: Timer } {
  let d = data as { version?: unknown; entries: Item[] };
  if (Array.isArray(data)) d = migrateV0(data as V0Item[]); // a file written before v1
  if (d.version !== VERSION) throw new Error(`unsupported save file version: ${JSON.stringify(d.version)}`);
  const timers = d.entries.filter((i) => i.running).map(toTimer);
  return { entries: d.entries.filter((i) => !i.running).map(toEntry), timer: timers[0] };
}

export function loadState(path: string): { entries: Entry[]; timer?: Timer } {
  if (!existsSync(path)) return { entries: [] };
  return read(JSON.parse(readFileSync(path, "utf8")));
}

export function load(path: string): Entry[] {
  return loadState(path).entries;
}

export function save(path: string, entries: Entry[], timer?: Timer): void {
  const items = entries.map(toItem);
  if (timer) items.push(timerItem(timer));
  const tmp = `${path}.tmp`;
  writeFileSync(tmp, `${JSON.stringify({ version: VERSION, entries: items }, null, 2)}\n`, "utf8");
  renameSync(tmp, path);
}

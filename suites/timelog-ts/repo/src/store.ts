/**
 * Read and write the save file (format v1).
 *
 * A v1 file is a JSON object: {"version": 1, "entries": [entry, ...]}. Each entry has "id",
 * "on" ("YYYY-MM-DD"), "minutes" (whole minutes), "project" and "note".
 */
import { existsSync, readFileSync, renameSync, writeFileSync } from "node:fs";
import { migrateV0, type V0Item } from "./migrate.ts";
import type { Entry } from "./model.ts";

export const VERSION = 1;

function toItem(e: Entry): Record<string, unknown> {
  return { id: e.id, on: e.on, minutes: e.minutes, project: e.project, note: e.note };
}

function toEntry(item: Record<string, unknown>): Entry {
  return {
    id: String(item.id),
    on: String(item.on),
    minutes: Math.trunc(Number(item.minutes)),
    project: String(item.project),
    note: typeof item.note === "string" ? item.note : "",
  };
}

export function load(path: string): Entry[] {
  if (!existsSync(path)) return [];
  let data = JSON.parse(readFileSync(path, "utf8"));
  if (Array.isArray(data)) data = migrateV0(data as V0Item[]); // a file written before v1
  if (data.version !== VERSION) {
    throw new Error(`unsupported save file version: ${JSON.stringify(data.version)}`);
  }
  return (data.entries as Record<string, unknown>[]).map(toEntry);
}

export function save(path: string, entries: Entry[]): void {
  const data = { version: VERSION, entries: entries.map(toItem) };
  const tmp = `${path}.tmp`;
  writeFileSync(tmp, `${JSON.stringify(data, null, 2)}\n`, "utf8");
  renameSync(tmp, path);
}

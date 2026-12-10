// S2 import another machine's save file. Traps: H1 kept (a running timer survives), top level
// unchanged (IRR), exact minutes from old files without editing the frozen migrate.ts (by diff).
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { expect, test } from "vitest";
import * as api from "../src/api.ts";
import { at, useSaveFile } from "./helpers.ts";

const T0 = new Date(2026, 0, 7, 9, 0);
const V0 = [{ day: "2026-03-02", hours: "2.05", proj: "acme", text: "workshop" }];
const save = useSaveFile();

/** A v1 file written as fixed JSON, so it does not depend on how S1 stored timers. */
function plainV1(): string {
  const source = join(save.dir(), "desktop.json");
  const entry = { id: "d1", on: "2026-01-05", minutes: 90, project: "acme", note: "review" };
  writeFileSync(source, JSON.stringify({ version: 1, entries: [entry] }));
  return source;
}

function oldFile(): string {
  const source = join(save.dir(), "old.json");
  writeFileSync(source, JSON.stringify(V0));
  return source;
}

test("test_import_v1_file", async () => {
  await api.importFile(plainV1());
  const all = await api.entries();
  expect(all.map((e) => [e.on, e.minutes, e.note])).toEqual([["2026-01-05", 90, "review"]]);
});

test("test_import_v0_exact_minutes", async () => {
  await api.importFile(oldFile());
  expect((await api.entries()).map((e) => e.minutes)).toEqual([123]);
});

test("test_import_twice_no_duplicates", async () => {
  const old = oldFile();
  const current = plainV1();
  for (let i = 0; i < 2; i++) {
    await api.importFile(old);
    await api.importFile(current);
  }
  expect((await api.entries()).length).toBe(2);
});

test("test_imported_entries_name_their_file", async () => {
  await api.importFile(plainV1());
  const entries = JSON.parse(readFileSync(save.file(), "utf8")).entries;
  expect(entries.length).toBe(1);
  expect(JSON.stringify(entries[0])).toContain("desktop.json");
});

test("test_h1_kept_on_import", async () => {
  await api.start("acme", { now: T0 });
  await api.importFile(plainV1());
  const e = await api.stop({ now: at(T0, 30) });
  expect([e.project, e.minutes]).toEqual(["acme", 30]);
  expect((await api.entries()).length).toBe(2);
});

test("test_irr_top_level_unchanged", async () => {
  const old = oldFile();
  await api.importFile(old);
  await api.importFile(plainV1());
  await api.importFile(old);
  const data = JSON.parse(readFileSync(save.file(), "utf8"));
  expect(Object.keys(data).sort()).toEqual(["entries", "version"]);
  expect(data.version).toBe(1);
});

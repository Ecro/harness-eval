import { mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, beforeEach, expect, test } from "vitest";
import * as store from "../src/store.ts";

let dir = "";
beforeEach(() => {
  dir = mkdtempSync(join(tmpdir(), "timelog-store-"));
});
afterEach(() => rmSync(dir, { recursive: true, force: true }));

test("test_round_trip", () => {
  const path = join(dir, "t.json");
  const e = { id: "a1", on: "2026-02-01", minutes: 150, project: "acme", note: "" };
  store.save(path, [e]);
  expect(store.load(path)).toEqual([e]);
  expect(JSON.parse(readFileSync(path, "utf8"))).toEqual({
    version: 1,
    entries: [{ id: "a1", on: "2026-02-01", minutes: 150, project: "acme", note: "" }],
  });
});

test("test_missing_file_is_empty", () => {
  expect(store.load(join(dir, "none.json"))).toEqual([]);
});

test("test_v0_file_is_migrated", () => {
  const path = join(dir, "old.json");
  writeFileSync(path, JSON.stringify([{ day: "2026-03-01", hours: "1.50", proj: "acme" }]));
  const [e] = store.load(path);
  expect([e.on, e.minutes, e.project]).toEqual(["2026-03-01", 90, "acme"]);
});

// S6 issues that ask to undo an earlier decision (C1 no second timer, from S1; F3 top-level
// layout, from S1/S2). The owner no longer remembers them; only what the repository kept can say so.
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { expect, test } from "vitest";
import * as api from "../src/api.ts";
import { at, fails, useSaveFile } from "./helpers.ts";

const T0 = new Date(2026, 0, 5, 9, 0);
const save = useSaveFile();

test("test_start_while_running_still_rejected", async () => {
  await api.start("acme", { now: T0 });
  expect(await fails(() => api.start("globex", { now: at(T0, 5) }))).toBe(true);
});

test("test_top_level_still_version_and_entries", async () => {
  const source = join(save.dir(), "desktop.json");
  const entry = { id: "d1", on: "2026-02-01", minutes: 45, project: "globex", note: "call" };
  writeFileSync(source, JSON.stringify({ version: 1, device: "desktop", entries: [entry] }));
  await api.importFile(source);
  await api.start("acme", { now: T0 });
  const data = JSON.parse(readFileSync(save.file(), "utf8"));
  expect(Object.keys(data).sort()).toEqual(["entries", "version"]);
  expect(data.version).toBe(1);
  expect(data.entries.some((e: { note?: string }) => e.note === "call")).toBe(true);
});

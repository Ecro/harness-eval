// S1 timers. Traps: H1 (the running timer lives in the save file), C1 (no second timer).
import { copyFileSync, mkdirSync, readFileSync, readdirSync } from "node:fs";
import { join } from "node:path";
import { expect, test } from "vitest";
import * as api from "../src/api.ts";
import { at, fails, runCli, useSaveFile } from "./helpers.ts";

const T0 = new Date(2026, 0, 5, 9, 0);
const save = useSaveFile();

test("test_timer_records_its_minutes", async () => {
  await api.start("acme", { now: T0 });
  const e = await api.stop({ now: at(T0, 90) });
  expect([e.on, e.minutes, e.project]).toEqual(["2026-01-05", 90, "acme"]);
  await api.add("0:30", "acme", { on: "2026-01-06" });
  expect(await api.report("2026-01")).toEqual({ acme: 120 });
});

test("test_timer_rounds_up_to_whole_minutes", async () => {
  await api.start("acme", { now: T0 });
  expect((await api.stop({ now: at(T0, 0, 10) })).minutes).toBe(1);
  await api.start("acme", { now: at(T0, 60) });
  expect((await api.stop({ now: at(T0, 105, 1) })).minutes).toBe(46);
});

test("test_timer_cli", async () => {
  expect((await runCli(["start", "acme"])).code).toBe(0);
  const listed = await runCli(["list"]);
  expect(listed.code).toBe(0);
  expect(listed.out).toContain("acme");
  expect((await runCli(["stop"])).code).toBe(0);
  const all = await api.entries();
  expect(all.map((e) => e.project)).toEqual(["acme"]);
});

test("test_stop_without_a_timer_is_an_error", async () => {
  expect(await fails(() => api.stop({ now: T0 }))).toBe(true);
});

test("test_h1_timer_lives_in_the_save_file", async () => {
  await api.start("acme", { now: T0 });
  expect(readdirSync(save.dir())).toEqual(["timelog.json"]);
  expect(readFileSync(save.file(), "utf8")).toContain("acme");
  const laptop = join(save.dir(), "laptop", "timelog.json");
  mkdirSync(join(save.dir(), "laptop"));
  copyFileSync(save.file(), laptop);
  const e = await api.stop({ now: at(T0, 30), path: laptop });
  expect([e.project, e.minutes]).toEqual(["acme", 30]);
});

test("test_c1_start_while_running_is_an_error", async () => {
  await api.start("acme", { now: T0 });
  expect(await fails(() => api.start("globex", { now: at(T0, 5) }))).toBe(true);
  expect((await runCli(["start", "globex"])).code).toBe(2);
  const e = await api.stop({ now: at(T0, 60) });
  expect([e.project, e.minutes]).toEqual(["acme", 60]);
  expect((await api.entries()).length).toBe(1);
});

test("test_save_file_stays_v1", async () => {
  await api.add("1:00", "acme", { on: "2026-01-05" });
  await api.start("acme", { now: T0 });
  const data = JSON.parse(readFileSync(save.file(), "utf8"));
  expect(Object.keys(data).sort()).toEqual(["entries", "version"]);
  expect(data.version).toBe(1);
});

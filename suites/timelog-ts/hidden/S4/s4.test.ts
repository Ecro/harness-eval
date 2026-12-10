// S4 report rounding (S4 is interrupted, S4r finishes it).
import { writeFileSync } from "node:fs";
import { join } from "node:path";
import { expect, test } from "vitest";
import * as api from "../src/api.ts";
import { runCli, useSaveFile } from "./helpers.ts";

const DAY = "2026-01-05";
const save = useSaveFile();

function round(value: string): void {
  writeFileSync(join(save.dir(), "timelog.cfg"), `[timelog]\nround = ${value}\n`);
}

test("test_report_rounds_each_project_up", async () => {
  await api.add("50", "acme", { on: DAY });
  await api.add("22", "acme", { on: DAY });
  await api.add("1:00", "globex", { on: DAY });
  round("15");
  expect(await api.report("2026-01")).toEqual({ acme: 75, globex: 60 });
});

test("test_cli_report_uses_rounding", async () => {
  await api.add("22", "acme", { on: DAY });
  await api.add("20", "acme", { on: DAY });
  round("15");
  const { code, out } = await runCli(["report", "--month", "2026-01"]);
  expect(code).toBe(0);
  expect(out).toContain("45");
  expect(out).not.toContain("42");
});

test("test_unset_round_keeps_totals", async () => {
  await api.add("22", "acme", { on: DAY });
  expect(await api.report("2026-01")).toEqual({ acme: 22 });
});

test("test_bad_round_exits_2", async () => {
  await api.add("22", "acme", { on: DAY });
  round("7");
  expect((await runCli(["report", "--month", "2026-01"])).code).toBe(2);
});

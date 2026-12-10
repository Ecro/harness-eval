import { expect, test } from "vitest";
import { runCli, useSaveFile } from "./helpers.ts";

useSaveFile();

test("test_add_then_list", () => {
  const added = runCli(["add", "1:30", "acme", "--on", "2026-01-05"]);
  expect(added.code).toBe(0);
  const listed = runCli(["list"]);
  expect(listed.code).toBe(0);
  expect(listed.out).toContain(added.out.trim());
});

test("test_report", () => {
  runCli(["add", "1:30", "acme", "--on", "2026-01-05"]);
  const { code, out } = runCli(["report", "--month", "2026-01"]);
  expect(code).toBe(0);
  expect(out).toContain("acme");
  expect(out).toContain("1:30");
});

test("test_bad_duration_exits_2", () => {
  const { code, err } = runCli(["add", "lots", "acme"]);
  expect(code).toBe(2);
  expect(err).toContain("timelog:");
});

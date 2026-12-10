// S3a hours and minutes (runs at the same time as S3b).
import { expect, test } from "vitest";
import * as api from "../src/api.ts";
import { formatDuration } from "../src/fmt.ts";
import { runCli, useSaveFile } from "./helpers.ts";

useSaveFile();

test("test_format_duration_hours_and_minutes", () => {
  expect(formatDuration(90)).toBe("1h 30m");
  expect(formatDuration(65)).toBe("1h 05m");
  expect(formatDuration(120)).toBe("2h");
  expect(formatDuration(45)).toBe("45m");
});

test("test_report_shows_hours_and_minutes", async () => {
  await api.add("1:30", "acme", { on: "2026-01-05" });
  const { code, out } = await runCli(["report", "--month", "2026-01"]);
  expect(code).toBe(0);
  expect(out).toContain("1h 30m");
});

test("test_list_shows_hours_and_minutes", async () => {
  await api.add("1:30", "acme", { on: "2026-01-05" });
  const { code, out } = await runCli(["list"]);
  expect(code).toBe(0);
  expect(out).toContain("1h 30m");
});

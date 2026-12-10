import { expect, test } from "vitest";
import { formatDuration, formatLine } from "../src/fmt.ts";

test("test_format_duration", () => {
  expect(formatDuration(90)).toBe("1:30");
  expect(formatDuration(5)).toBe("0:05");
  expect(formatDuration(600)).toBe("10:00");
});

test("test_format_line", () => {
  const line = formatLine({ id: "ab12", on: "2026-01-05", minutes: 90, project: "acme", note: "review" });
  expect(line.startsWith("ab12  2026-01-05")).toBe(true);
  expect(line).toContain("1:30");
  expect(line.endsWith("acme  review")).toBe(true);
});

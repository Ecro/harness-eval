import { expect, test } from "vitest";
import { parseDuration } from "../src/duration.ts";

test("test_parse_duration", () => {
  expect(parseDuration("1:30")).toBe(90);
  expect(parseDuration("45")).toBe(45);
  expect(parseDuration("0:05")).toBe(5);
});

test.each(["", "abc", "0", "0:00", "1:60", "-5", "1.5"])("test_bad_durations %j", (text) => {
  expect(() => parseDuration(text)).toThrow();
});

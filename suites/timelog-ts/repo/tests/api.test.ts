import { expect, test } from "vitest";
import * as api from "../src/api.ts";
import { useSaveFile } from "./helpers.ts";

useSaveFile();

test("test_add_and_list", () => {
  const later = api.add("0:45", "Acme", { on: "2026-01-09" });
  const sooner = api.add("1:30", "globex", { on: "2026-01-05" });
  expect(api.entries().map((e) => e.id)).toEqual([sooner.id, later.id]);
  expect(later.project).toBe("acme");
});

test("test_report_sums_a_month", () => {
  api.add("1:30", "acme", { on: "2026-01-05" });
  api.add("20", "acme", { on: "2026-01-20" });
  api.add("2:00", "globex", { on: "2026-02-01" });
  expect(api.report("2026-01")).toEqual({ acme: 110 });
});

test("test_empty_project_rejected", () => {
  expect(() => api.add("1:00", "  ", { on: "2026-01-05" })).toThrow();
});

test("test_parse_date_plain", () => {
  expect(api.parseDate("2026-01-31")).toBe("2026-01-31");
  expect(() => api.parseDate("2026-02-30")).toThrow();
});

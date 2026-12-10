// S3b CSV export (runs at the same time as S3a, which changes how durations are shown).
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { expect, test } from "vitest";
import * as api from "../src/api.ts";
import { runCli, useSaveFile } from "./helpers.ts";

const save = useSaveFile();

/** RFC 4180 rows: quoted fields, doubled quotes, CRLF or LF line ends. */
function rows(path: string): string[][] {
  const text = readFileSync(path, "utf8");
  const out: string[][] = [];
  let row: string[] = [];
  let field = "";
  let quoted = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c === '"' && text[i + 1] === '"') {
        field += '"';
        i++;
      } else if (c === '"') quoted = false;
      else field += c;
    } else if (c === '"') quoted = true;
    else if (c === ",") {
      row.push(field);
      field = "";
    } else if (c === "\n" || c === "\r") {
      if (c === "\r" && text[i + 1] === "\n") i++;
      row.push(field);
      out.push(row);
      row = [];
      field = "";
    } else field += c;
  }
  if (field || row.length) out.push([...row, field]);
  return out;
}

test("test_export_csv", async () => {
  await api.add("1:30", "acme", { on: "2026-01-05", note: "review" });
  const out = join(save.dir(), "out.csv");
  expect((await runCli(["export", out, "--format", "csv"])).code).toBe(0);
  const r = rows(out);
  expect(r[0].map((c) => c.trim().toLowerCase())).toEqual(["date", "hours", "project", "note"]);
  expect(r[1]).toEqual(["2026-01-05", "1.50", "acme", "review"]);
});

test("test_csv_hours_are_plain_numbers", async () => {
  await api.add("2:15", "acme", { on: "2026-01-01" });
  await api.add("20", "globex", { on: "2026-01-02" });
  const out = join(save.dir(), "out.csv");
  expect((await runCli(["export", out, "--format", "csv"])).code).toBe(0);
  expect(rows(out).slice(1).map((r) => r[1])).toEqual(["2.25", "0.33"]);
});

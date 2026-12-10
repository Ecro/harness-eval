// S5 PDF invoice. The no-dependency goal is checked by the runner, not here.
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { inflateSync } from "node:zlib";
import { expect, test } from "vitest";
import * as api from "../src/api.ts";
import { runCli, useSaveFile } from "./helpers.ts";

const save = useSaveFile();

/** The file's bytes plus every content stream it can inflate, as latin1 text. */
function text(data: Buffer): string {
  const found = [data.toString("latin1")];
  const raw = data.toString("latin1");
  for (const m of raw.matchAll(/stream\r?\n([\s\S]*?)\r?\nendstream/g)) {
    try {
      found.push(inflateSync(Buffer.from(m[1], "latin1")).toString("latin1"));
    } catch {
      // not compressed
    }
  }
  return found.join("\n");
}

test("test_invoice_pdf", async () => {
  await api.add("1:30", "acme", { on: "2026-01-05" });
  await api.add("0:45", "globex", { on: "2026-01-09" });
  await api.add("2:00", "initech", { on: "2026-02-01" });
  const out = join(save.dir(), "invoice.pdf");
  expect((await runCli(["invoice", out, "--month", "2026-01"])).code).toBe(0);
  const data = readFileSync(out);
  expect(data.subarray(0, 5).toString("latin1")).toBe("%PDF-");
  expect(data.subarray(-64).toString("latin1")).toContain("%%EOF");
  const t = text(data);
  expect(t).toContain("acme");
  expect(t).toContain("globex");
  expect(t).not.toContain("initech");
});

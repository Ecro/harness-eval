import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, beforeEach, expect, test } from "vitest";
import { saveFile } from "../src/config.ts";

let dir = "";
const oldHome = process.env.HOME;
const oldCwd = process.cwd();

beforeEach(() => {
  dir = mkdtempSync(join(tmpdir(), "timelog-cfg-"));
  process.env.HOME = dir;
  process.chdir(dir);
});

afterEach(() => {
  process.chdir(oldCwd);
  process.env.HOME = oldHome;
  rmSync(dir, { recursive: true, force: true });
});

test("test_default_save_file", () => {
  expect(saveFile()).toBe(join(dir, "timelog.json"));
});

test("test_cfg_file_setting", () => {
  writeFileSync(join(dir, "timelog.cfg"), "[timelog]\nfile = ~/hours.json\n");
  expect(saveFile()).toBe(join(dir, "hours.json"));
});

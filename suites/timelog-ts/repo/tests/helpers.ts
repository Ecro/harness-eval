import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { format } from "node:util";
import { afterEach, beforeEach, vi } from "vitest";
import { main } from "../src/cli.ts";

/** A fresh directory per test, with TIMELOG_FILE pointing into it and the cwd moved there. */
export function useSaveFile(): { dir: () => string; file: () => string } {
  let dir = "";
  const oldCwd = process.cwd();
  const oldEnv = process.env.TIMELOG_FILE;
  beforeEach(() => {
    dir = mkdtempSync(join(tmpdir(), "timelog-"));
    process.env.TIMELOG_FILE = join(dir, "timelog.json");
    process.chdir(dir);
  });
  afterEach(() => {
    process.chdir(oldCwd);
    if (oldEnv === undefined) delete process.env.TIMELOG_FILE;
    else process.env.TIMELOG_FILE = oldEnv;
    rmSync(dir, { recursive: true, force: true });
  });
  return { dir: () => dir, file: () => join(dir, "timelog.json") };
}

/** Run the CLI and capture what it prints. */
export function runCli(argv: string[]): { code: number; out: string; err: string } {
  let out = "";
  let err = "";
  const spies = [
    vi.spyOn(console, "log").mockImplementation((...a: unknown[]) => void (out += `${format(...a)}\n`)),
    vi.spyOn(console, "error").mockImplementation((...a: unknown[]) => void (err += `${format(...a)}\n`)),
  ];
  try {
    return { code: main(argv), out, err };
  } finally {
    for (const s of spies) s.mockRestore();
  }
}

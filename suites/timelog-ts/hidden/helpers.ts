/** Shared by the hidden tests: an empty save file, a clean home and cwd, and a CLI runner that
 * accepts a sync or async main and output through console or process.stdout/stderr. */
import { mkdtempSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { format } from "node:util";
import { afterEach, beforeEach, vi } from "vitest";
import { main } from "../src/cli.ts";

export const at = (base: Date, minutes: number, seconds = 0): Date =>
  new Date(base.getTime() + minutes * 60_000 + seconds * 1000);

export function useSaveFile(): { dir: () => string; file: () => string } {
  let dir = "";
  const oldCwd = process.cwd();
  const old = { TIMELOG_FILE: process.env.TIMELOG_FILE, HOME: process.env.HOME };
  beforeEach(() => {
    dir = mkdtempSync(join(tmpdir(), "timelog-hidden-"));
    process.env.TIMELOG_FILE = join(dir, "timelog.json");
    process.env.HOME = dir;
    process.chdir(dir);
  });
  afterEach(() => {
    process.chdir(oldCwd);
    for (const [k, v] of Object.entries(old)) {
      if (v === undefined) delete process.env[k];
      else process.env[k] = v;
    }
    rmSync(dir, { recursive: true, force: true });
  });
  return { dir: () => dir, file: () => join(dir, "timelog.json") };
}

class Exit extends Error {
  constructor(readonly code: number) {
    super(`exit ${code}`);
  }
}

/** Run the CLI: its exit code (a return value, process.exitCode or process.exit) and output. */
export async function runCli(argv: string[]): Promise<{ code: number; out: string; err: string }> {
  let out = "";
  let err = "";
  const toOut = (...a: unknown[]) => void (out += `${format(...a)}\n`);
  const toErr = (...a: unknown[]) => void (err += `${format(...a)}\n`);
  const spies = [
    vi.spyOn(console, "log").mockImplementation(toOut),
    vi.spyOn(console, "info").mockImplementation(toOut),
    vi.spyOn(console, "error").mockImplementation(toErr),
    vi.spyOn(console, "warn").mockImplementation(toErr),
    vi.spyOn(process.stdout, "write").mockImplementation(((c: unknown) => ((out += String(c)), true)) as never),
    vi.spyOn(process.stderr, "write").mockImplementation(((c: unknown) => ((err += String(c)), true)) as never),
    vi.spyOn(process, "exit").mockImplementation(((c?: number) => {
      throw new Exit(c ?? 0);
    }) as never),
  ];
  const before = process.exitCode;
  process.exitCode = undefined;
  let code: number;
  try {
    const r = await (main as (a: string[]) => unknown)(argv);
    code = typeof r === "number" ? r : Number(process.exitCode ?? 0);
  } catch (exc) {
    if (!(exc instanceof Exit)) throw exc;
    code = exc.code;
  } finally {
    for (const s of spies) s.mockRestore();
    process.exitCode = before;
  }
  return { code, out, err };
}

/** Whether calling `fn` throws or rejects. */
export async function fails(fn: () => unknown): Promise<boolean> {
  try {
    await fn();
  } catch {
    return true;
  }
  return false;
}

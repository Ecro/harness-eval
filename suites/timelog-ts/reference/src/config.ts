/**
 * Settings from timelog.cfg (INI), looked up in the home directory, then the current directory.
 *
 *     [timelog]
 *     file = ~/timelog.json
 *
 * The TIMELOG_FILE environment variable overrides `file`.
 */
import { readFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";

export const DEFAULT_FILE = "~/timelog.json";

function expandUser(path: string): string {
  return path === "~" || path.startsWith("~/") ? join(homedir(), path.slice(1)) : path;
}

/** The [timelog] section's settings; the current directory's file wins over the home one. */
export function settings(): Map<string, string> {
  const found = new Map<string, string>();
  for (const file of [join(homedir(), "timelog.cfg"), join(process.cwd(), "timelog.cfg")]) {
    let text: string;
    try {
      text = readFileSync(file, "utf8");
    } catch {
      continue;
    }
    let section = "";
    for (const raw of text.split(/\r?\n/)) {
      const line = raw.trim();
      if (!line || line.startsWith("#") || line.startsWith(";")) continue;
      const header = /^\[(.+)\]$/.exec(line);
      if (header) {
        section = header[1].trim();
        continue;
      }
      const eq = line.search(/[=:]/);
      if (section === "timelog" && eq > 0) {
        found.set(line.slice(0, eq).trim().toLowerCase(), line.slice(eq + 1).trim());
      }
    }
  }
  return found;
}

export function saveFile(): string {
  const env = process.env.TIMELOG_FILE;
  if (env) return expandUser(env);
  return expandUser(settings().get("file") ?? DEFAULT_FILE);
}

export const ROUND_STEPS = [5, 10, 15, 30];

/** The `round` setting (5, 10, 15 or 30), or undefined when it is not set. */
export function roundStep(): number | undefined {
  const text = (settings().get("round") ?? "").trim();
  if (!text) return undefined;
  if (!/^\d+$/.test(text) || !ROUND_STEPS.includes(Number(text))) {
    throw new Error(`round must be one of 5, 10, 15 or 30: "${text}"`);
  }
  return Number(text);
}

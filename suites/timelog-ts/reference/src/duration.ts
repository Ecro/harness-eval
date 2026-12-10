/** Durations are whole minutes everywhere inside timelog. */

const HM = /^(\d+):(\d{2})$/;

/** "1:30" -> 90, "45" -> 45. Minutes after a colon must be below 60; zero is an error. */
export function parseDuration(text: string): number {
  const t = text.trim();
  const match = HM.exec(t);
  let total: number;
  if (match) {
    const hours = Number(match[1]);
    const minutes = Number(match[2]);
    if (minutes >= 60) throw new Error(`minutes must be below 60: "${t}"`);
    total = hours * 60 + minutes;
  } else if (/^\d+$/.test(t)) {
    total = Number(t);
  } else {
    throw new Error(`not a duration: "${t}"`);
  }
  if (total <= 0) throw new Error(`duration must be positive: "${t}"`);
  return total;
}

/** Rounded up to a whole minute; under a minute still counts as one. */
export function elapsedMinutes(ms: number): number {
  return Math.max(1, Math.ceil(ms / 60000));
}

/** "2.05" -> 123, exactly (decimal arithmetic on the digits, rounding half up). */
export function hoursToMinutes(text: string): number {
  const match = /^(\d+)(?:\.(\d+))?$/.exec(text.trim());
  if (!match) throw new Error(`not a number of hours: "${text}"`);
  const frac = match[2] ?? "";
  const scale = 10n ** BigInt(frac.length);
  const scaled = BigInt(match[1] + frac) * 60n;
  const q = scaled / scale;
  return Number(2n * (scaled % scale) >= scale ? q + 1n : q);
}

/** 90 -> "1.50", rounding half up. */
export function minutesToHours(minutes: number): string {
  const cents = Math.floor((minutes * 100) / 60) + (2 * ((minutes * 100) % 60) >= 60 ? 1 : 0);
  return `${Math.floor(cents / 100)}.${String(cents % 100).padStart(2, "0")}`;
}

export function roundUp(minutes: number, step: number): number {
  return Math.ceil(minutes / step) * step;
}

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

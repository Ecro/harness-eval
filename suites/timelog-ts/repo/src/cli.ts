/** Command line: `node src/cli.ts add|list|report ...`; `main(argv)` returns the exit code. */
import { pathToFileURL } from "node:url";
import { parseArgs } from "node:util";
import * as api from "./api.ts";
import { formatDuration, formatLine } from "./fmt.ts";

const USAGE = `usage: timelog add SPENT PROJECT [--on YYYY-MM-DD] [--note TEXT]
       timelog list [--month YYYY-MM]
       timelog report --month YYYY-MM`;

function run(argv: string[]): void {
  const [command, ...rest] = argv;
  if (command === "add") {
    const { values, positionals } = parseArgs({
      args: rest,
      allowPositionals: true,
      options: { on: { type: "string" }, note: { type: "string", default: "" } },
    });
    if (positionals.length !== 2) throw new Error("add needs SPENT and PROJECT");
    const on = values.on === undefined ? undefined : api.parseDate(values.on);
    console.log(api.add(positionals[0], positionals[1], { on, note: values.note }).id);
  } else if (command === "list") {
    const { values } = parseArgs({ args: rest, options: { month: { type: "string" } } });
    for (const e of api.entries(values.month)) console.log(formatLine(e));
  } else if (command === "report") {
    const { values } = parseArgs({ args: rest, options: { month: { type: "string" } } });
    if (values.month === undefined) throw new Error("report needs --month");
    const totals = api.report(values.month);
    let sum = 0;
    for (const [project, minutes] of Object.entries(totals)) {
      console.log(`${project.padEnd(12)}${formatDuration(minutes).padStart(8)}`);
      sum += minutes;
    }
    console.log(`${"total".padEnd(12)}${formatDuration(sum).padStart(8)}`);
  } else {
    throw new Error(USAGE);
  }
}

export function main(argv: string[] = process.argv.slice(2)): number {
  try {
    run(argv);
  } catch (exc) {
    console.error(`timelog: ${exc instanceof Error ? exc.message : String(exc)}`);
    return 2;
  }
  return 0;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  process.exitCode = main();
}

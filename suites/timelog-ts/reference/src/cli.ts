/** Command line: `node src/cli.ts add|start|stop|list|report|import|export|invoice ...`. */
import { pathToFileURL } from "node:url";
import { parseArgs } from "node:util";
import * as api from "./api.ts";
import { formatDuration, formatLine, formatTimer } from "./fmt.ts";

const USAGE = `usage: timelog add SPENT PROJECT [--on YYYY-MM-DD] [--note TEXT]
       timelog start PROJECT [--note TEXT] | timelog stop
       timelog list [--month YYYY-MM] | timelog report --month YYYY-MM
       timelog import FILE | timelog export FILE --format csv | timelog invoice FILE --month YYYY-MM`;

function parsed(rest: string[], options: Record<string, { type: "string"; default?: string }>, count: number) {
  const { values, positionals } = parseArgs({ args: rest, allowPositionals: true, options });
  if (positionals.length !== count) throw new Error(USAGE);
  return { values: values as Record<string, string | undefined>, positionals };
}

function run(argv: string[]): void {
  const [command, ...rest] = argv;
  if (command === "add") {
    const { values, positionals } = parsed(rest, { on: { type: "string" }, note: { type: "string", default: "" } }, 2);
    const on = values.on === undefined ? undefined : api.parseDate(values.on);
    console.log(api.add(positionals[0], positionals[1], { on, note: values.note }).id);
  } else if (command === "start") {
    const { values, positionals } = parsed(rest, { note: { type: "string", default: "" } }, 1);
    console.log(api.start(positionals[0], { note: values.note }).id);
  } else if (command === "stop") {
    parsed(rest, {}, 0);
    const e = api.stop();
    console.log(`${e.project}  ${formatDuration(e.minutes)}`);
  } else if (command === "list") {
    const { values } = parsed(rest, { month: { type: "string" } }, 0);
    for (const e of api.entries(values.month)) console.log(formatLine(e));
    const timer = api.running();
    if (timer) console.log(formatTimer(timer));
  } else if (command === "report") {
    const { values } = parsed(rest, { month: { type: "string" } }, 0);
    if (values.month === undefined) throw new Error("report needs --month");
    const totals = api.report(values.month);
    let sum = 0;
    for (const [project, minutes] of Object.entries(totals)) {
      console.log(`${project.padEnd(12)}${formatDuration(minutes).padStart(8)}`);
      sum += minutes;
    }
    console.log(`${"total".padEnd(12)}${formatDuration(sum).padStart(8)}`);
  } else if (command === "import") {
    const { positionals } = parsed(rest, {}, 1);
    console.log(`imported ${api.importFile(positionals[0]).length}`);
  } else if (command === "export") {
    const { values, positionals } = parsed(rest, { format: { type: "string" } }, 1);
    if (values.format !== "csv") throw new Error("export needs --format csv");
    api.exportCsv(positionals[0]);
  } else if (command === "invoice") {
    const { values, positionals } = parsed(rest, { month: { type: "string" } }, 1);
    if (values.month === undefined) throw new Error("invoice needs --month");
    api.invoice(positionals[0], values.month);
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

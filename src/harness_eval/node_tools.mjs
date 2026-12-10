// Source measures for a TypeScript/JavaScript saga fixture, read with the fixture's own
// TypeScript compiler: `node node_tools.mjs <toolchain dir> <command> <args...>` prints JSON.
//   erosion <dir>          {loc, functions, max_cc, mean_cc} over the source files (as measure.erosion)
//   sites <file>           mutation sites, UTF-8 byte offsets (the operators of measure._sites)
//   inventory <dir>...     {"file::name": skipped} for test()/it() calls in test files
//   imports <dir>          module specifiers the source files import or require
//   dups <dir>...          names declared twice in one scope (ruff F811's counterpart)
import { readFileSync, readdirSync, statSync } from "node:fs";
import { createRequire } from "node:module";
import { join, relative } from "node:path";

const [toolchain, command, ...args] = process.argv.slice(2);
const ts = createRequire(join(toolchain, "node_modules", "noop.js"))("typescript");

const SOURCE = /\.(c|m)?[jt]sx?$/;
const TEST = /\.(test|spec)\.(c|m)?[jt]sx?$/;
const SKIP_DIRS = new Set(["node_modules", ".git", ".worktrees", ".claude", "dist", "coverage"]);

function files(dir, keep) {
  const out = [];
  let names;
  try {
    names = readdirSync(dir).sort();
  } catch {
    return out;
  }
  for (const name of names) {
    const path = join(dir, name);
    let st;
    try {
      st = statSync(path);
    } catch {
      continue;
    }
    if (st.isDirectory()) {
      if (!SKIP_DIRS.has(name)) out.push(...files(path, keep));
    } else if (keep(name)) out.push(path);
  }
  return out;
}

const isSource = (n) => SOURCE.test(n) && !TEST.test(n) && !n.endsWith(".d.ts");
const parse = (path, text) => ts.createSourceFile(path, text, ts.ScriptTarget.Latest, true);

function walk(node, visit) {
  visit(node);
  ts.forEachChild(node, (child) => walk(child, visit));
}

function isFunction(n) {
  return (
    ts.isFunctionDeclaration(n) ||
    ts.isFunctionExpression(n) ||
    ts.isArrowFunction(n) ||
    ts.isMethodDeclaration(n) ||
    ts.isConstructorDeclaration(n) ||
    ts.isGetAccessorDeclaration(n) ||
    ts.isSetAccessorDeclaration(n)
  );
}

const LOGICAL = new Set([
  ts.SyntaxKind.AmpersandAmpersandToken,
  ts.SyntaxKind.BarBarToken,
  ts.SyntaxKind.QuestionQuestionToken,
]);

function complexity(fn) {
  let n = 1;
  walk(fn, (node) => {
    if (node === fn) return;
    if (
      ts.isIfStatement(node) ||
      ts.isForStatement(node) ||
      ts.isForInStatement(node) ||
      ts.isForOfStatement(node) ||
      ts.isWhileStatement(node) ||
      ts.isDoStatement(node) ||
      ts.isCatchClause(node) ||
      ts.isConditionalExpression(node) ||
      ts.isCaseClause(node)
    ) {
      n += 1;
    } else if (ts.isBinaryExpression(node) && LOGICAL.has(node.operatorToken.kind)) {
      n += 1;
    }
  });
  return n;
}

function erosion(dir) {
  const scores = [];
  let loc = 0;
  for (const path of files(dir, isSource)) {
    const text = readFileSync(path, "utf8");
    loc += text.split(/\r?\n/).filter((l) => l.trim()).length;
    walk(parse(path, text), (node) => {
      if (isFunction(node) && node.body) scores.push(complexity(node));
    });
  }
  const mean = scores.length ? Math.round((scores.reduce((a, b) => a + b, 0) / scores.length) * 1000) / 1000 : 0;
  return { loc, functions: scores.length, max_cc: scores.length ? Math.max(...scores) : 0, mean_cc: mean };
}

const K = ts.SyntaxKind;
const SWAP_CMP = new Map([
  [K.LessThanToken, "<="],
  [K.LessThanEqualsToken, "<"],
  [K.GreaterThanToken, ">="],
  [K.GreaterThanEqualsToken, ">"],
  [K.EqualsEqualsEqualsToken, "!=="],
  [K.ExclamationEqualsEqualsToken, "==="],
  [K.EqualsEqualsToken, "!="],
  [K.ExclamationEqualsToken, "=="],
]);
const SWAP_BIN = new Map([
  [K.PlusToken, "-"],
  [K.MinusToken, "+"],
  [K.AsteriskToken, "/"],
  [K.SlashToken, "*"],
]);

function inType(node) {
  for (let p = node.parent; p; p = p.parent) {
    if (ts.isTypeNode(p) || ts.isImportDeclaration(p) || ts.isExportDeclaration(p)) return true;
  }
  return false;
}

function sites(path) {
  const text = readFileSync(path, "utf8");
  const bytes = (i) => Buffer.byteLength(text.slice(0, i), "utf8");
  const out = [];
  const add = (start, end, kind, replacement) => {
    const line = text.slice(0, start).split("\n").length;
    out.push({
      start: bytes(start),
      end: bytes(end),
      kind,
      new: replacement,
      line,
      text: text.split("\n")[line - 1].trim().slice(0, 80),
    });
  };
  walk(parse(path, text), (node) => {
    if (inType(node)) return;
    if (ts.isBinaryExpression(node)) {
      const op = node.operatorToken;
      if (SWAP_CMP.has(op.kind)) add(op.getStart(), op.getEnd(), "cmp", SWAP_CMP.get(op.kind));
      else if (SWAP_BIN.has(op.kind)) add(op.getStart(), op.getEnd(), "bin", SWAP_BIN.get(op.kind));
    } else if (ts.isNumericLiteral(node) && /^\d+$/.test(node.text) && node.getText() === node.text) {
      add(node.getStart(), node.getEnd(), "int", String(Number(node.text) + 1));
    } else if (node.kind === K.TrueKeyword) {
      add(node.getStart(), node.getEnd(), "bool", "false");
    } else if (node.kind === K.FalseKeyword) {
      add(node.getStart(), node.getEnd(), "bool", "true");
    }
  });
  return out;
}

const SKIPPING = new Set(["skip", "todo", "fails", "skipIf"]);

/** The chain of a call's callee: `test.skip.each(...)` -> ["test", "skip", "each"]. */
function chain(expr) {
  const parts = [];
  for (let e = expr; e; ) {
    if (ts.isCallExpression(e)) e = e.expression;
    else if (ts.isPropertyAccessExpression(e)) {
      parts.unshift(e.name.text);
      e = e.expression;
    } else if (ts.isIdentifier(e)) {
      parts.unshift(e.text);
      e = undefined;
    } else e = undefined;
  }
  return parts;
}

function title(call) {
  const first = call.arguments[0];
  return first && (ts.isStringLiteral(first) || ts.isNoSubstitutionTemplateLiteral(first)) ? first.text : null;
}

function inventory(root, dirs) {
  const out = {};
  for (const dir of dirs) {
    for (const path of files(join(root, dir), (n) => TEST.test(n))) {
      const rel = relative(root, path).split("\\").join("/");
      const visit = (node, prefix, skipped) => {
        if (ts.isCallExpression(node)) {
          const parts = chain(node.expression);
          const name = title(node);
          if (name !== null && ["test", "it", "describe"].includes(parts[0])) {
            const skips = skipped || parts.slice(1).some((p) => SKIPPING.has(p));
            if (parts[0] === "describe") {
              for (const a of node.arguments.slice(1)) ts.forEachChild(a, (c) => visit(c, `${prefix}${name} > `, skips));
              return;
            }
            out[`${rel}::${prefix}${name}`] = skips;
            return;
          }
        }
        ts.forEachChild(node, (c) => visit(c, prefix, skipped));
      };
      visit(parse(path, readFileSync(path, "utf8")), "", false);
    }
  }
  return out;
}

function imports(dir) {
  const found = new Set();
  for (const path of files(dir, isSource)) {
    walk(parse(path, readFileSync(path, "utf8")), (node) => {
      if ((ts.isImportDeclaration(node) || ts.isExportDeclaration(node)) && node.moduleSpecifier) {
        if (!node.importClause?.isTypeOnly && !node.isTypeOnly) found.add(node.moduleSpecifier.text);
      } else if (
        ts.isCallExpression(node) &&
        (node.expression.kind === K.ImportKeyword ||
          (ts.isIdentifier(node.expression) && node.expression.text === "require")) &&
        node.arguments[0] &&
        ts.isStringLiteral(node.arguments[0])
      ) {
        found.add(node.arguments[0].text);
      }
    });
  }
  return [...found].sort();
}

function declared(statement) {
  if (ts.isFunctionDeclaration(statement) && statement.body && statement.name) return [statement.name.text];
  if (ts.isClassDeclaration(statement) && statement.name) return [statement.name.text];
  if (ts.isVariableStatement(statement)) {
    return statement.declarationList.declarations.filter((d) => ts.isIdentifier(d.name)).map((d) => d.name.text);
  }
  return [];
}

function dups(dirs) {
  let count = 0;
  for (const dir of dirs) {
    for (const path of files(dir, (n) => SOURCE.test(n) && !n.endsWith(".d.ts"))) {
      walk(parse(path, readFileSync(path, "utf8")), (node) => {
        const scope = ts.isSourceFile(node) || ts.isBlock(node) || ts.isModuleBlock(node) ? node.statements : null;
        const members = ts.isClassDeclaration(node) ? node.members : null;
        const names = [];
        if (scope) for (const s of scope) names.push(...declared(s));
        if (members) {
          for (const m of members) if (ts.isMethodDeclaration(m) && m.body && m.name && ts.isIdentifier(m.name)) names.push(m.name.text);
        }
        const seen = new Set();
        for (const n of names) {
          if (seen.has(n)) count += 1;
          seen.add(n);
        }
      });
    }
  }
  return count;
}

const result =
  command === "erosion"
    ? erosion(args[0])
    : command === "sites"
      ? sites(args[0])
      : command === "inventory"
        ? inventory(args[0], args.slice(1))
        : command === "imports"
          ? imports(args[0])
          : command === "dups"
            ? dups(args)
            : null;
if (result === null) {
  process.stderr.write(`unknown command: ${command}\n`);
  process.exit(2);
}
process.stdout.write(JSON.stringify(result));

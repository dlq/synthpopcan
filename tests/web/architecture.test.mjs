import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { posix } from "node:path";
import test from "node:test";
import { parse } from "acorn";

const root = new URL("../../src/synthpopcan/web/", import.meta.url);
const layers = {
  entry: ["app"],
  feature: ["runs-workbench", "small-area-workflow"],
  view: ["form-utils", "localization-ui", "result-ui", "run-list"],
  transport: ["http", "run-api", "run-events"],
  shared: [
    "cli-commands",
    "csv",
    "ipf-messages",
    "localization",
    "model-messages",
    "operation-sequencer",
    "preview",
    "run-workbench-model",
    "small-area-messages",
    "small-area-request",
    "starter-files",
  ],
};
const allowed = {
  entry: ["feature", "view", "transport", "shared"],
  feature: ["view", "transport", "shared"],
  view: ["view", "shared"],
  transport: ["transport", "shared"],
  shared: ["shared"],
};

const assignments = Object.entries(layers).flatMap(([layer, names]) =>
  names.map((name) => [`${name}.mjs`, layer]),
);
const layerOf = new Map(assignments);

function imports(name, code) {
  const targets = new Set();
  function visit(node) {
    if (!node || typeof node !== "object") return;
    if (
      node.source &&
      [
        "ImportDeclaration",
        "ImportExpression",
        "ExportAllDeclaration",
        "ExportNamedDeclaration",
      ].includes(node.type)
    ) {
      const specifier = node.source.value;
      assert.ok(
        typeof specifier === "string" && /^\.\.?\//.test(specifier),
        `${name}: expected a literal relative import at offset ${node.start}`,
      );
      const target = posix.join(posix.dirname(name), specifier);
      assert.ok(layerOf.has(target), `${name}: unknown module ${target}`);
      assert.ok(
        allowed[layerOf.get(name)].includes(layerOf.get(target)),
        `${name} cannot import ${target}`,
      );
      targets.add(target);
    }
    for (const child of Object.values(node)) visit(child);
  }
  visit(parse(code, { ecmaVersion: "latest", sourceType: "module" }));
  return targets;
}

function checkCycles(graph) {
  const done = new Set();
  const path = new Set();
  function visit(name) {
    if (done.has(name)) return;
    assert.ok(!path.has(name), `Circular import: ${[...path, name].join(" -> ")}`);
    path.add(name);
    for (const target of graph.get(name)) visit(target);
    path.delete(name);
    done.add(name);
  }
  for (const name of graph.keys()) visit(name);
}

test("every browser module belongs to one layer and imports inward without cycles", () => {
  const names = readdirSync(root, { recursive: true }).filter((name) =>
    /\.[cm]?js$/.test(name),
  );
  assert.deepEqual(names.sort(), assignments.map(([name]) => name).sort());
  const graph = new Map(
    names.map((name) => [
      name,
      imports(name, readFileSync(new URL(name, root), "utf8")),
    ]),
  );
  checkCycles(graph);
});

test("reject outward imports, sibling features, re-exports and unresolved imports", () => {
  for (const code of [
    'import "./app.mjs";',
    'export * from "./runs-workbench.mjs";',
    'export { bindRunsWorkbench } from "./runs-workbench.mjs";',
    'async function load() { await import("./runs-workbench.mjs"); }',
  ]) {
    assert.throws(() => imports("small-area-workflow.mjs", code), /cannot import/);
  }
  assert.throws(() => imports("csv.mjs", "import(variable)"), /literal relative/);
  assert.throws(() => imports("csv.mjs", 'import "./missing.mjs"'), /unknown module/);
  assert.equal(imports("csv.mjs", '// import "./app.mjs"').size, 0);
});

test("report the full browser import cycle", () => {
  assert.throws(
    () =>
      checkCycles(
        new Map([
          ["a", ["b"]],
          ["b", ["c"]],
          ["c", ["a"]],
        ]),
      ),
    /a -> b -> c -> a/,
  );
});

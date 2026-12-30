import { readFileSync, writeFileSync } from "node:fs";

const spec = JSON.parse(readFileSync("../docs/openapi.json", "utf8"));
const lines = [
  "// Сгенерировано npm run generate из docs/openapi.json.",
  'import type { components, operations } from "./types";',
  'import { request } from "./http";',
  'type Schema = components["schemas"];',
];
for (const [path, methods] of Object.entries(spec.paths)) {
  for (const [method, op] of Object.entries(methods)) {
    const name = op.operationId.replace(/_([a-z])/g, (_, c) => c.toUpperCase());
    const success = Object.entries(op.responses).find(([code]) => code.startsWith("2"))[1];
    const shape = success.content?.["application/json"].schema;
    const entity = (shape?.items ?? shape)?.$ref.split("/").pop();
    const result = entity ? 'Schema["' + entity + '"]' + (shape.items ? "[]" : "") : "void";
    const args = [],
      options = [];
    let url = JSON.stringify(path);
    for (const p of op.parameters.filter((p) => p.in === "path")) {
      args.push(
        p.name + ': operations["' + op.operationId + '"]["parameters"]["path"]["' + p.name + '"]',
      );
      url = url.replace("{" + p.name + '}"', '" + encodeURIComponent(' + p.name + ")");
    }
    if (op.parameters.some((p) => p.in === "query")) {
      args.push('query: operations["' + op.operationId + '"]["parameters"]["query"]');
      options.push("query");
    }
    if (op.requestBody) {
      args.push(
        'body: Schema["' +
          op.requestBody.content["application/json"].schema.$ref.split("/").pop() +
          '"]',
      );
      options.push("body");
    }
    args.push("signal?: AbortSignal");
    lines.push(
      "",
      "export function " + name + "(" + args.join(", ") + ") {",
      "  return request<" +
        result +
        '>("' +
        method.toUpperCase() +
        '", ' +
        url +
        ", { " +
        [...options, "signal"].join(", ") +
        " });",
      "}",
    );
  }
}
writeFileSync("src/api/client.ts", lines.join("\n") + "\n");

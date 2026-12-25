import { readdir, readFile } from "node:fs/promises";
import path from "node:path";

/** Khóa là file hoặc thư mục (kết thúc bằng "/"). Giá trị là những nơi được phép import. */
export type Rules = Record<string, readonly string[]>;

export interface BoundaryProblem {
  kind: "forbidden" | "unlisted" | "cycle";
  detail: string;
}

// Bắt import, export ... from và import() với đường dẫn viết thẳng.
const IMPORT = /(?:\bfrom\s*|\bimport\s*\(?\s*)["'](\.{1,2}\/[^"']+)["']/g;

export async function checkBoundaries(root: string, rules: Rules): Promise<BoundaryProblem[]> {
  const files = (await readdir(root, { recursive: true }))
    .map((file) => file.replaceAll("\\", "/"))
    .filter((file) => file.endsWith(".ts") && !file.endsWith(".test.ts"))
    .sort();
  const problems: BoundaryProblem[] = [];
  const graph = new Map<string, string[]>();

  for (const file of files) {
    const owner = matching(Object.keys(rules), file);
    // File mới phải được khai báo, nếu không kiểm tra sẽ im lặng bỏ qua nó.
    if (owner === undefined) {
      problems.push({ kind: "unlisted", detail: file });
    }
    const source = stripComments(await readFile(path.join(root, file), "utf8"));
    const targets = [...source.matchAll(IMPORT)].map((match) =>
      path.posix.normalize(path.posix.join(path.posix.dirname(file), match[1]!)),
    );
    graph.set(file, targets);
    if (owner === undefined) continue;
    for (const target of targets) {
      const sameFolder = owner.endsWith("/") && target.startsWith(owner);
      if (!sameFolder && matching(rules[owner]!, target) === undefined) {
        problems.push({ kind: "forbidden", detail: `${file} -> ${target}` });
      }
    }
  }
  for (const cycle of findCycles(graph)) {
    problems.push({ kind: "cycle", detail: cycle.join(" -> ") });
  }
  return problems;
}

function matching(entries: readonly string[], file: string): string | undefined {
  return entries.find((entry) => (entry.endsWith("/") ? file.startsWith(entry) : file === entry));
}

function stripComments(source: string): string {
  return source.replace(/\/\*[\s\S]*?\*\//g, "").replace(/^\s*\/\/.*$/gm, "");
}

function findCycles(graph: Map<string, string[]>): string[][] {
  const done = new Set<string>();
  const cycles: string[][] = [];
  const visit = (node: string, trail: string[]) => {
    const start = trail.indexOf(node);
    if (start >= 0) {
      cycles.push([...trail.slice(start), node]);
      return;
    }
    if (done.has(node)) return;
    for (const next of graph.get(node) ?? []) visit(next, [...trail, node]);
    done.add(node);
  };
  for (const node of graph.keys()) visit(node, []);
  return cycles;
}

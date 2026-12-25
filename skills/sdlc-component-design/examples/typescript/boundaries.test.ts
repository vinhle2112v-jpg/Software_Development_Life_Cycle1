import assert from "node:assert/strict";
import { mkdir, mkdtemp, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { checkBoundaries } from "./boundaries.ts";

const API = fileURLToPath(
  new URL("../../../sdlc-api-design/examples/typescript/", import.meta.url),
);

async function project(files: Record<string, string>, run: (root: string) => Promise<void>) {
  const root = await mkdtemp(path.join(tmpdir(), "boundaries-"));
  try {
    for (const [name, text] of Object.entries(files)) {
      await mkdir(path.dirname(path.join(root, name)), { recursive: true });
      await writeFile(path.join(root, name), text);
    }
    await run(root);
  } finally {
    await rm(root, { recursive: true });
  }
}

test("API mẫu theo đúng phụ thuộc đã khai báo", async () => {
  const problems = await checkBoundaries(API, {
    "contract.ts": [],
    "store.ts": ["contract.ts"],
    "validate.ts": ["contract.ts"],
    "handler.ts": ["contract.ts", "store.ts", "validate.ts"],
  });
  assert.deepEqual(problems, []);
});

test("phát hiện phụ thuộc bị cấm và file chưa khai báo", async () => {
  await project(
    {
      "domain/leave.ts": 'import { db } from "../infra/db.ts";',
      "domain/rules.ts": 'import type { Leave } from "./leave.ts";',
      "infra/db.ts": '// import "../domain/leave.ts"\nexport const db = 1;',
      "extra.ts": 'const lazy = () => import("./domain/leave.ts");',
    },
    async (root) => {
      const problems = await checkBoundaries(root, { "domain/": [], "infra/": ["domain/"] });
      assert.deepEqual(problems, [
        { kind: "forbidden", detail: "domain/leave.ts -> infra/db.ts" },
        { kind: "unlisted", detail: "extra.ts" },
      ]);
    },
  );
});

test("phát hiện vòng kể cả khi từng chiều đều được phép", async () => {
  await project(
    {
      "a.ts": 'export * from "./b.ts";',
      "b.ts": 'import "./c.ts";',
      "c.ts": "import {\n  a,\n} from './a.ts';",
    },
    async (root) => {
      const problems = await checkBoundaries(root, {
        "a.ts": ["b.ts"],
        "b.ts": ["c.ts"],
        "c.ts": ["a.ts"],
      });
      assert.deepEqual(problems, [{ kind: "cycle", detail: "a.ts -> b.ts -> c.ts -> a.ts" }]);
    },
  );
});

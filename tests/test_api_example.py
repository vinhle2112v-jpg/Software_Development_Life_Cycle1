"""The API design example must run and must match its own contract."""

import json, re, shutil, subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/sdlc"))
from bridge.project import skill

EXAMPLES = ROOT / "skills/sdlc-api-design/examples"
CODE = EXAMPLES / "typescript"
METHODS = ("get", "post", "put", "patch", "delete")

# Calls the example handler and prints each response as one JSON row.
SAMPLES = """
const { createHandler } = await import(process.argv[1] + "handler.ts");
const { MemoryLeaveStore } = await import(process.argv[1] + "store.ts");
const store = new MemoryLeaveStore();
const handle = createHandler({
  store, logError() {},
  authenticate: async (r) => r.headers.get("Authorization"),
});
const rows = [];
async function call(operation, method, path, headers = {}, body) {
  const url = "https://api.example.com/v1/leave-requests" + path;
  const init = { method, body, headers: { Authorization: "an", ...headers } };
  if (headers.Authorization === null) delete init.headers.Authorization;
  const r = await handle(new Request(url, init));
  const row = { operation, status: r.status, headers: Object.fromEntries(r.headers) };
  row.body = await r.json();
  rows.push(row);
  return row;
}
const json = { "Content-Type": "application/json" };
const key = () => ({ ...json, "Idempotency-Key": crypto.randomUUID() });
const body = '{"type":"annual","startDate":"2030-03-04","endDate":"2030-03-05"}';
const out = { Authorization: null };
const make = (h, b = body) => call("createLeaveRequest", "POST", "", h, b);
const list = (q, h) => call("listLeaveRequests", "GET", q, h);
const get = (id, h) => call("getLeaveRequest", "GET", "/" + id, h);
const cancel = (id, h) => call("cancelLeaveRequest", "POST", `/${id}/cancel`, h);
const same = key();
const a = (await make(same)).body.id;
await make(same, body.replace("annual", "sick"));
const b = (await make(key())).body.id;
await make(key(), "{");
await make(json);
await make(key(), '{"x":1}');
await make({ ...key(), "Content-Type": "text/plain" });
await make({ ...key(), ...out });
await list("?limit=1"); await list(""); await list("?limit=0"); await list("?cursor=x");
await list("", out);
await get(a); await get("none"); await get(a, out);
const v1 = { "If-Match": '"v1"' };
await cancel(a); await cancel(a, { "If-Match": '"v7"' }); await cancel(a, v1);
await cancel("none", v1); await cancel(a, out);
store.approve(b);
await cancel(b, { "If-Match": '"v2"' });
store.create = store.list = store.find = store.cancel = async () => { throw new Error("x"); };
await make(key()); await list(""); await get(a); await cancel(a, v1);
console.log(JSON.stringify(rows));
"""


def node(*args):
    return subprocess.run(
        ["node", *args], capture_output=True, text=True, encoding="utf-8", timeout=60
    )


def runs_typescript():
    if not shutil.which("node"):
        return False
    major, minor = map(int, node("--version").stdout.strip("v\n").split(".")[:2])
    return (major, minor) >= (22, 18) and (major, minor) not in {
        (23, n) for n in range(6)
    }


def contract():
    try:
        import yaml
    except ImportError:
        raise unittest.SkipTest("PyYAML is not installed")
    return yaml.safe_load((EXAMPLES / "openapi.yaml").read_text(encoding="utf-8"))


class ApiExample(unittest.TestCase):
    def test_readable_from_an_installed_project(self):
        for path in EXAMPLES.rglob("*"):
            if path.is_file():
                name = path.relative_to(EXAMPLES.parent).as_posix()
                self.assertTrue(skill("sdlc-api-design", name), name)

    def test_error_codes_agree(self):
        text = (EXAMPLES / "openapi.yaml").read_text(encoding="utf-8")
        listed = text[text.index("    Problem:\n") :]
        listed = set(re.findall(r"^            - (\w+)$", listed, re.M))
        types = (CODE / "contract.ts").read_text(encoding="utf-8")
        union = types[types.index("export type ProblemCode") :].split(";")[0]
        self.assertEqual(set(re.findall(r'"(\w+)"', union)), listed)
        filled = json.loads(
            (EXAMPLES / "api_contracts.json").read_text(encoding="utf-8")
        )
        self.assertEqual({e["code"] for e in filled["errors"]}, listed)

    def test_filled_example_uses_the_template(self):
        template = json.loads(skill("sdlc-api-design", "templates/output.json"))
        filled = json.loads(skill("sdlc-api-design", "examples/api_contracts.json"))
        self.assertEqual(set(filled), set(template))
        for name, rows in filled.items():
            for row in rows:
                self.assertEqual(set(row), set(template[name][0]), name)

    @unittest.skipUnless(runs_typescript(), "Node.js 22.18 or newer is required")
    def test_typescript(self):
        result = node("--test", (CODE / "*.test.ts").as_posix())
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertNotIn("# pass 0\n", result.stdout)

    @unittest.skipUnless(runs_typescript(), "Node.js 22.18 or newer is required")
    def test_responses_match_contract(self):
        try:
            from jsonschema import Draft202012Validator
        except ImportError:
            self.skipTest("jsonschema is not installed")
        spec = contract()
        operations = {
            op["operationId"]: op
            for path in spec["paths"].values()
            for method, op in path.items()
            if method in METHODS
        }

        def resolve(value):
            while "$ref" in value:
                target = spec
                for part in value["$ref"][2:].split("/"):
                    target = target[part]
                value = target
            return value

        result = node(
            "--input-type=module", "-e", SAMPLES, CODE.resolve().as_uri() + "/"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        seen = set()
        for row in json.loads(result.stdout):
            name, status = row["operation"], str(row["status"])
            with self.subTest(operation=name, status=status):
                self.assertIn(status, operations[name]["responses"])
                response = resolve(operations[name]["responses"][status])
                kind = row["headers"]["content-type"].split(";")[0]
                schema = response["content"][kind]["schema"]
                schema = dict(schema, components=spec["components"])
                Draft202012Validator(schema).validate(row["body"])
                known = resolve(schema)["properties"]
                self.assertLessEqual(set(row["body"]), set(known))
                for header, value in response.get("headers", {}).items():
                    if resolve(value).get("required"):
                        self.assertIn(header.lower(), row["headers"])
                seen.add((name, status))
        documented = {(k, s) for k, op in operations.items() for s in op["responses"]}
        self.assertEqual(seen, documented)


if __name__ == "__main__":
    unittest.main()

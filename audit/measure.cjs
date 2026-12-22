const { getEncoding } = require("js-tiktoken");
const enc = getEncoding("o200k_base");
const rows=JSON.parse(require('node:fs').readFileSync(0,'utf8'))
process.stdout.write(JSON.stringify(rows.map(({text,...x})=>({...x,tokens:enc.encode(text).length,bytes:Buffer.byteLength(text)}))))

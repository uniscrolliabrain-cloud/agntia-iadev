import {test} from "node:test";
import assert from "node:assert/strict";
import {extractSymbols} from "./symbols.mjs";
test("extracts declarations and static imports",()=>{
 const r=extractSymbols("src/a.ts","a".repeat(40),Buffer.from('import {x} from "./x";\nclass A { run() {} }\ninterface B {}'));
 assert.equal(r.state,"complete");
 assert.deepEqual(r.symbols.map(s=>s.name),["A","A.run","B"]);
 assert.equal(r.imports[0].module,"./x");
 assert.equal(r.symbols[1].line_start,2);
});
test("rejects malformed source and revision",()=>{
 assert.equal(extractSymbols("a.ts","a".repeat(40),Buffer.from("const =")) .state,"parse_failed");
 assert.throws(()=>extractSymbols("a.ts","HEAD",Buffer.from("")));
});

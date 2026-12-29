import readline from "node:readline";
import * as gole from "@gole-number-system/gole-core";
const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
for await (const line of rl) {
  try {
    const req = JSON.parse(line);
    if (req.op !== "convert") throw new Error("Unsupported operation");
    if (typeof gole.toGole !== "function" || typeof gole.toGolePUA !== "function")
      throw new Error("Expected toGole() and toGolePUA() exports are unavailable");
    const s = String(req.value);
    const result = { input:s, gole:String(gole.toGole(s)), pua:String(gole.toGolePUA(s)),
      pairs:typeof gole.golePairs === "function" ? gole.golePairs(s) : null,
      count:typeof gole.goleCount === "function" ? gole.goleCount(s) : null };
    console.log(JSON.stringify({ok:true,result}));
  } catch (e) { console.log(JSON.stringify({ok:false,error:String(e.message ?? e)})); }
}

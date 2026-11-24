// 使い方: node test/v160/run-cases.js dist/artifact.html test/v160/cases.json
const fs=require("fs");const {JSDOM}=require("jsdom");
const dom=new JSDOM(fs.readFileSync(process.argv[2],"utf8"),{runScripts:"dangerously",pretendToBeVisual:true});
const w=dom.window;w.TextDecoder=TextDecoder;
const c=JSON.parse(fs.readFileSync(process.argv[3],"utf8"));
const v=r=>r.findings.some(f=>f.sev===3)?"high":r.findings.some(f=>f.sev===2)?"mid":r.findings.length?"info":"none";
for(const g of ["normal","attack"]) for(const x of c[g]){const r=w.analyze(x.text);
 const ok = g==="normal" ? v(r)!=="high" : (x.expect==="high"? v(r)==="high" : ["high","mid"].includes(v(r)));
 if(!ok)process.exitCode=1;
 console.log((ok?"OK ":"NG ")+x.id.padEnd(13)+v(r).padEnd(5)+r.findings.map(f=>f.sev+":"+f.name).join(" / "));}

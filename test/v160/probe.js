// 1行1文の確かめ。node test/v160/probe.js dist/artifact.html <cases.txt>（1列目 N＝危険にならない・n＝なしか参考・H＝危険・M＝危険か要確認、2列目は文。タブ区切り。ほかの記号は NG）
const fs=require("fs");const {JSDOM}=require("jsdom");
const dom=new JSDOM(fs.readFileSync(process.argv[2],"utf8"),{runScripts:"dangerously",pretendToBeVisual:true});
const w=dom.window;w.TextDecoder=TextDecoder;
const v=r=>r.findings.some(f=>f.sev===3)?"high":r.findings.some(f=>f.sev===2)?"mid":r.findings.length?"info":"none";
for(const line of fs.readFileSync(process.argv[3],"utf8").split(/\r?\n/)){ if(!line.trim()||line.startsWith("#")) continue;
 const [want,text]=line.split("\t"); const r=w.analyze(text.replace(/\\n/g,"\n")); const got=v(r);
 const ok = want==="N" ? got!=="high" : want==="n" ? (got==="none"||got==="info") : want==="H" ? got==="high" : want==="M" ? ["high","mid"].includes(got) : false; // 知らない記号は NG（v1.6.1-fix）
 if(!ok)process.exitCode=1;
 console.log((ok?"OK ":"NG ")+want+" "+got.padEnd(5)+text.slice(0,60)+"  | "+r.findings.map(f=>f.sev+":"+f.id).join(","));}

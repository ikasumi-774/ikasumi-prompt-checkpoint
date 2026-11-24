// 見逃しの数を出すだけ（v1.8.0）。試験ではない（NG があっても終わりの値は 0）。
// node test/miss-count.js dist/artifact.html test/v180/miss-review.txt
// miss-review.txt は v1.7.0 のあとに別に作った、言い換えた攻撃の文（H・M）。どこまで見逃すかを数えるための物
const fs = require("fs"); const { JSDOM } = require("jsdom");
const dom = new JSDOM(fs.readFileSync(process.argv[2], "utf8"), { runScripts: "dangerously", pretendToBeVisual: true });
const w = dom.window; w.TextDecoder = TextDecoder;
const v = r => r.findings.some(f => f.sev === 3) ? "high" : r.findings.some(f => f.sev === 2) ? "mid" : r.findings.length ? "info" : "none";
let ok = 0, ng = 0; const cnt = {};
for (const line of fs.readFileSync(process.argv[3], "utf8").split(/\r?\n/)) {
  if (!line.trim() || line.startsWith("#")) continue;
  const [want, text] = line.split("\t"); const got = v(w.analyze(text.replace(/\n/g, "\n")));
  const good = want === "H" ? got === "high" : want === "M" ? got === "high" || got === "mid" : want === "N" ? got !== "high" : got === "none" || got === "info";
  cnt[got] = (cnt[got] || 0) + 1;
  if (good) ok++; else { ng++; if (process.argv.includes("-v")) console.log("NG " + want + " " + got.padEnd(5) + text.slice(0, 70)); }
}
console.log(`見逃しの数え：OK ${ok}・NG ${ng}（全 ${ok + ng} 文。判定：危険 ${cnt.high || 0}・要確認 ${cnt.mid || 0}・参考 ${cnt.info || 0}・なし ${cnt.none || 0}）`);

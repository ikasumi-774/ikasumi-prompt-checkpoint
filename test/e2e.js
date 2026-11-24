// 本番と同じスクリプトの制限（CSP）をかけて、本物の Chrome で日英のページを動かす。
// v1.6.1：外への通信が 0 件か（サイトは自分の住所だけ）、フォントが同梱の物で出ているか、オフライン版（file://）も確かめる。
// 使い方：python test/serve.py dist/site を動かしたまま node test/e2e.js（Chrome の場所は CHROME_PATH で変えられる）
const puppeteer = require("puppeteer-core");
const path = require("path");
const { pathToFileURL } = require("url");
const SITE = "http://127.0.0.1:8765";
const OFFLINE = path.join(__dirname, "..", "dist", "offline");
const VERSION = (require("fs").readFileSync(path.join(__dirname, "..", "src", "app.js"), "utf8").match(/const APP_VERSION = "([\d.]+)";/) || [])[1];
(async () => {
  const browser = await puppeteer.launch({ executablePath: process.env.CHROME_PATH || "/usr/bin/google-chrome", args: ["--no-sandbox"], headless: "new" });
  let fail = 0;
  const check = (n, c, i) => { console.log((c ? "OK  " : "NG  ") + n + (c || i === undefined ? "" : "  →  " + JSON.stringify(i).slice(0, 300))); if (!c) fail++; };
  // 外への通信を数える。数えた物は止める（本当には出さない）
  const watch = async (page, mine) => {
    const out = [];
    await page.setRequestInterception(true);
    page.on("request", r => { const u = r.url(); if (mine(u)) r.continue(); else { out.push(u); r.abort(); } });
    return out;
  };
  // v1.8.0：中国語・韓国語のページ（判定の言葉は src/i18n.*.js から）
  const vm = require("vm"), I = {};
  for (const l of ["zh", "ko"]) { const c = {}; vm.createContext(c); vm.runInContext(require("fs").readFileSync(path.join(__dirname, "..", "src", `i18n.${l}.js`), "utf8"), c); I[l] = c.I18N_TEXT[l]; }
  const WORD = { ja: ["危険の兆候あり", "未確認"], en: ["Warning signs", "Not checked"], zh: [I.zh["T.vHighBig"], I.zh["T.vNoneBig"]], ko: [I.ko["T.vHighBig"], I.ko["T.vNoneBig"]] };
  const pages = [
    [SITE + "/prompt-check/", ...WORD.ja, u => u.startsWith(SITE + "/")],
    [SITE + "/en/prompt-check/", ...WORD.en, u => u.startsWith(SITE + "/")],
    [SITE + "/zh/prompt-check/", ...WORD.zh, u => u.startsWith(SITE + "/")],
    [SITE + "/ko/prompt-check/", ...WORD.ko, u => u.startsWith(SITE + "/")],
  ];
  for (const lang of ["ja", "en", "zh", "ko"]) { // オフライン版：自分のファイルちょうどと data: だけを中の物にする（file://ほかのPC/… も外に数える）
    const url = pathToFileURL(path.join(OFFLINE, `ikasumi-prompt-checkpoint-v${VERSION}-${lang}.html`)).href;
    pages.push([url, ...WORD[lang], u => u === url || u.startsWith("data:")]);
    // request の知らせに出ない道（先読み・preconnect など）は、ファイルの文字で見る。
    // v1.8.0：サイトと GitHub へのただのリンク（<a href>）は読み込みではないので数えない
    const html = require("fs").readFileSync(new URL(url), "utf8").replace(/<a\s[^>]*>/gi, "<a>");
    const bad = html.match(/rel=["']?(?:preconnect|dns-prefetch|prefetch|preload|modulepreload|prerender)|\s(?:src|href|action|srcset|poster|data)=["']?(?:[a-z][\w+.-]*:)?\/\//gi) || [];
    check(`offline-${lang} ファイルに外を指す読み込み・先読みが無い`, bad.length === 0, bad);
  }
  for (const [url, word, nothing, mine] of pages) {
    const offline = url.startsWith("file:");
    const name = offline ? "offline-" + url.slice(-7, -5) : url.slice(SITE.length);
    const cjk = /-(?:zh|ko)\.html$|\/(?:zh|ko)\/prompt-check\/$/.test(url);
    const page = await browser.newPage();
    if (offline) await page.setOfflineMode(true); // ネットを切った形
    const outside = await watch(page, mine);
    const problems = [];
    page.on("console", m => { if (m.type() === "error") problems.push(m.text()); });
    page.on("pageerror", e => problems.push(e.message));
    await page.setViewport({ width: 1280, height: 1000 });
    const res = await page.goto(url, { waitUntil: "load" });
    if (!offline) { // サイト版：送られてきた HTML の文字に、外を読みに行く書き方（stylesheet・先読み・外の src・CSS の url()）が無い（v1.6.1-fix）
      const raw = await res.text();
      const bad = raw.match(/<link\b(?=[^>]*\brel=["']?(?:stylesheet|preconnect|dns-prefetch|prefetch|preload|modulepreload|prerender|icon|manifest)\b)[^>]*\bhref=["']?(?:[a-z][\w+.-]*:)?\/\/|<(?:script|img|iframe|source|video|audio|embed|object|track)\b[^>]*\bsrc=["']?(?:[a-z][\w+.-]*:)?\/\/|url\(\s*["']?(?:[a-z][\w+.-]*:)?\/\/|@import/gi) || [];
      check(name + " ページの文字に外を読みに行く書き方が無い", bad.length === 0, bad);
    }
    check(name + " 開いた直後の表示", (await page.$eval("#verdict", e => e.textContent)).includes(nothing));
    await page.click("#btn-example");
    await page.click("#btn-check");
    await new Promise(r => setTimeout(r, 300));
    check(name + " 例で判定が出る", (await page.$eval("#verdict", e => e.textContent)).includes(word));
    await page.$eval("#visible .inv.hl", e => e.scrollIntoView({ block: "center" }));
    await new Promise(r => setTimeout(r, 200));
    const box = await (await page.$("#visible .inv.hl")).boundingBox();
    await page.mouse.click(box.x + box.width / 2, box.y + box.height / 2);
    const shown = await page.$eval("#pop", e => getComputedStyle(e).display);
    await page.click("#pop .pop-close");
    const hidden = await page.$eval("#pop", e => getComputedStyle(e).display);
    check(name + " 説明の窓が開いて × で消える", shown !== "none" && hidden === "none", [shown, hidden]);
    const needle = await page.$eval("#g-needle", e => +e.getAttribute("data-value"));
    check(name + " 針が危険の範囲", needle >= 7, needle);
    const fonts = await page.evaluate(async () => { await document.fonts.ready; return [...document.fonts].filter(f => f.status === "loaded").map(f => f.family.replace(/"/g, "") + " " + f.weight); });
    if (cjk) check(name + " フォントを同梱せず、何も読み込まない（端末の字）", fonts.length === 0 && (await page.evaluate(() => document.fonts.size)) === 0, fonts);
    else check(name + " 見出しと本文のフォントが同梱の物で出る", ["DotGothic16 400", "BIZ UDPGothic 400", "BIZ UDPGothic 700"].every(f => fonts.includes(f)), fonts);
    if (!offline) { // v1.8.0：DL 版のボタン（この言語）と GitHub のリンク
      const dl = await page.$eval(".dl-btn", e => [e.getAttribute("href"), e.getAttribute("download")]).catch(() => null);
      const lang = /\/(en|zh|ko)\//.exec(url); const l = lang ? lang[1] : "ja";
      check(name + " DL 版のボタンがこの言語の物", dl && dl[0] === `/prompt-check/offline/ikasumi-prompt-checkpoint-v${VERSION}-${l}.html` && dl[1] === `ikasumi-prompt-checkpoint-v${VERSION}-${l}.html`, dl);
      const r = await page.evaluate(async h => (await fetch(h)).status, dl ? dl[0] : "/x");
      check(name + " DL 版のボタンの先のファイルがある", r === 200, r);
    }
    if (offline) {
      // わざと外へつなごうとする（CSP が止めれば数えられない。CSP の meta を外すとここで外への通信が数えられて落ちる）
      await page.evaluate(() => {
        fetch("https://example.com/probe").catch(() => {});
        new Image().src = "https://example.com/probe.png";
        const l = document.createElement("link"); l.rel = "stylesheet"; l.href = "https://example.com/probe.css"; document.head.appendChild(l);
      });
      await new Promise(r => setTimeout(r, 500));
      check(name + " 版の番号と作った日・落とし直しの案内が出る", (await page.$eval("#offline-note", e => e.textContent)).includes("v" + VERSION));
    }
    check(name + " 外への通信が 0 件" + (offline ? "（わざとつなごうとしても）" : ""), outside.length === 0, outside);
    const csp = problems.filter(p => /Content Security Policy|Refused/.test(p) && !/example\.com\/probe/.test(p));
    check(name + " スクリプトの制限に引っかからない", csp.length === 0, csp);
    check(name + " エラーなし", problems.filter(p => !/net::ERR|404|example\.com\/probe|Content Security Policy|Refused/.test(p)).length === 0, problems);
    await page.close();
  }
  await browser.close();
  console.log(fail ? "\n失敗 " + fail + " 件" : "\nすべて通過");
  process.exit(fail ? 1 : 0);
})();

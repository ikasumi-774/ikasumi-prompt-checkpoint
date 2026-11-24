# いかすみプロンプト検問所を組み立てる
#   src/app.js と src/style.css と src/page.ja.html・page.en.html から、
#   1) dist/artifact.html   … claude.ai の自分専用ページ用（日本語・1枚にまとめる）
#   2) dist/test-en.html・test-zh.html・test-ko.html … 試験用（英語・中国語・韓国語の1枚。artifact と同じ扱い）
#   3) dist/site/…          … ikasumiworks.com 用（スクリプトは別ファイル。サイトの安全設定で、ページに直接書いたスクリプトは動かないため）
#   4) dist/offline/…       … 配るオフライン版（日英中韓の1枚ずつ・SHA256SUMS.txt）。サイトにも同じ物を dist/site/prompt-check/offline/ に置く
# フォントは fonts/ の絞った物を同梱する（Google Fonts は読まない）。fonts/ は tools/make_fonts.py で作る
# v1.8.0：中国語（簡体字・zh-CN）と韓国語（ko）。画面の言葉は src/i18n.zh.js・i18n.ko.js、ページとサイトの文は src/site.zh.json・site.ko.json。
#   中・韓のページは page.en.html を元に、site.*.json の「page」の組で文を置きかえて作る。フォントは同梱せず端末の字（style.css の :lang）
# を作る。使い方：python3 build.py
import base64, datetime, hashlib, html, json, os, pathlib, re

ROOT = pathlib.Path(__file__).parent
SRC = ROOT / "src"
DIST = ROOT / "dist"

app = (SRC / "app.js").read_text(encoding="utf-8")
style = (SRC / "style.css").read_text(encoding="utf-8")
# 中国語・韓国語の言葉（v1.8.0）
I18N_LANGS = ["zh", "ko"]
I18N_JS = {l: (SRC / f"i18n.{l}.js").read_text(encoding="utf-8") for l in I18N_LANGS}
SITE_JSON = {l: json.loads((SRC / f"site.{l}.json").read_text(encoding="utf-8")) for l in I18N_LANGS}
# 1枚の HTML に app.js をそのまま入れるので、</script と <!-- があると壊れる（v1.6.1-fix）
for name, js in [("app.js", app), *((f"i18n.{l}.js", I18N_JS[l]) for l in I18N_LANGS)]:
    if "</script" in js.lower() or "<!--" in js:
        raise SystemExit(name + " に </script か <!-- があります（1枚の HTML が壊れます）")
version = re.search(r'const APP_VERSION = "([\d.]+)";', app).group(1)

SITE = "https://ikasumiworks.com"
GITHUB = "https://github.com/ikasumi-774/ikasumi-prompt-checkpoint"
LANGS = ["ja", "en", "zh", "ko"]
HTML_LANG = {"ja": "ja", "en": "en", "zh": "zh-CN", "ko": "ko"}
LANG_NAME = {"ja": "日本語", "en": "English", **{l: SITE_JSON[l]["lang_name"] for l in I18N_LANGS}}
PATH = {"ja": "/prompt-check/", "en": "/en/prompt-check/", "zh": "/zh/prompt-check/", "ko": "/ko/prompt-check/"}
# /zh/・/ko/ のトップ・プライバシー・ご利用については無いので、英語の物へつなぐ
HOME = {"ja": "/", "en": "/en/", "zh": "/en/", "ko": "/en/"}
SITE_TEXT = {
    "ja": {
        "desc": "プロンプトの安全性チェック。ネットで拾ったプロンプトに、プロンプトインジェクション（指示の上書き・聞き出し・外への送信）や画面に表示されない見えない文字がないかを、AI に渡す前にブラウザの中だけで確認できる無料のページです。日本語・英語のほか、中国語・韓国語・スペイン語・フランス語・ドイツ語・ロシア語・ポルトガル語の主な手口にも対応。",
        "og_title": "プロンプトの安全性チェック｜いかすみプロンプト検問所",
        "title": "いかすみプロンプト検問所",
        "feedback": '見逃しや誤検知に気づいたら、X の <a href="https://x.com/ikasumi_works" rel="noopener">@ikasumi_works</a> まで教えてください。',
        "privacy": "プライバシー", "terms": "ご利用について", "source": "ソースコード（GitHub）", "site_link": "サイト（ikasumiworks.com）",
        "sep": " ・ ",
    },
    "en": {
        "desc": "Free prompt safety check. Scan a prompt for prompt injection and invisible characters before you give it to an AI. Runs only in your browser.",
        "og_title": "Prompt Safety Check | ikasumi Prompt Checkpoint",
        "title": "ikasumi Prompt Checkpoint",
        "feedback": 'If you notice a miss or a false alarm, let me know on X at <a href="https://x.com/ikasumi_works" rel="noopener">@ikasumi_works</a>.',
        "privacy": "Privacy", "terms": "Terms of use", "source": "Source code (GitHub)", "site_link": "Website (ikasumiworks.com)",
        "sep": " · ",
    },
}
for _l in I18N_LANGS:
    _j = SITE_JSON[_l]
    SITE_TEXT[_l] = {k: _j[k] for k in ["desc", "og_title", "title", "feedback", "privacy", "terms", "source", "site_link"]}
    SITE_TEXT[_l]["sep"] = " · "
PRIVACY = {"ja": "/privacy.html", "en": "/en/privacy.html", "zh": "/en/privacy.html", "ko": "/en/privacy.html"}
TERMS = {"ja": "/license.html", "en": "/en/license.html", "zh": "/en/license.html", "ko": "/en/license.html"}


def lang_link(l, cls=""):
    hl = HTML_LANG[l]
    return f'<a href="{PATH[l]}" hreflang="{hl}" lang="{hl}"{cls}>{LANG_NAME[l]}</a>'


def nav(lang):
    # 言語の切り替え（v1.8.0：日本語・英語・中国語・韓国語）
    s = SITE_TEXT[lang]["sep"]
    return f'<p class="sitenav"><a href="{HOME[lang]}">← ikasumi works</a>' + "".join(s + lang_link(l) for l in LANGS if l != lang) + "</p>\n"


def site_foot(lang):
    t = SITE_TEXT[lang]
    return (f'    <p>{t["feedback"]}</p>\n'
            f'    <p class="sitelinks"><a href="{HOME[lang]}">ikasumi works</a><a href="{PRIVACY[lang]}">{t["privacy"]}</a><a href="{TERMS[lang]}">{t["terms"]}</a>'
            f'<a href="{GITHUB}" rel="noopener">{t["source"]}</a><span>© ikasumi works</span></p>\n')


def head_extra(lang):
    s = SITE_TEXT[lang]
    url = SITE + PATH[lang]
    alt = "".join(f'<link rel="alternate" hreflang="{HTML_LANG[l]}" href="{SITE}{PATH[l]}">\n' for l in LANGS)
    return (
        f'<meta name="description" content="{html.escape(s["desc"])}">\n'
        f'<link rel="canonical" href="{url}">\n'
        + alt +
        f'<link rel="alternate" hreflang="x-default" href="{SITE}/prompt-check/">\n'
        f'<meta property="og:title" content="{html.escape(s["og_title"])}">\n'
        f'<meta property="og:description" content="{html.escape(s["desc"])}">\n'
        f'<meta property="og:type" content="website">\n'
        f'<meta property="og:url" content="{url}">\n'
        f'<meta property="og:image" content="{SITE}/img/apps/prompt-check-og.png">\n'
        f'<meta name="twitter:card" content="summary">\n'
        f'<meta name="twitter:image" content="{SITE}/img/apps/prompt-check-og.png">\n'
        '<link rel="icon" href="/favicon.ico" sizes="48x48">\n'
        '<link rel="icon" href="/icon-192.png" type="image/png" sizes="192x192">\n'
        '<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
        # 構造化データ（実行されないデータなので、サイトの安全設定でも止まらない）
        '<script type="application/ld+json">' + json.dumps(ld(lang, url), ensure_ascii=False) + '</script>\n'
    )


def ld(lang, url):
    s = SITE_TEXT[lang]
    return {
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": s["title"],
        "alternateName": "ikasumi Prompt Checkpoint" if lang == "ja" else "いかすみプロンプト検問所",
        "url": url,
        "description": s["desc"],
        "applicationCategory": "SecurityApplication",
        "operatingSystem": "Any (web browser)",
        "inLanguage": HTML_LANG[lang],
        "isAccessibleForFree": True,
        "softwareVersion": version,
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY" if lang == "ja" else "USD"},
        "author": {"@type": "Organization", "name": "ikasumi works", "url": SITE + HOME[lang]},
    }


# ---- フォント（v1.6.1）：Google Fonts から読まず、fonts/ の絞った物を同梱する（tools/make_fonts.py で作る） ----
# 中国語・韓国語のページ（v1.8.0）は同梱しない（絞ったフォントに字が無いため。style.css の :lang で端末の字にする）
FONTS = ROOT / "fonts"
FONT_FACES = [  # (CSS の名前, 太さ, ファイル)
    ("DotGothic16", 400, "DotGothic16-Regular.subset.woff2"),
    ("BIZ UDPGothic", 400, "BIZUDPGothic-Regular.subset.woff2"),
    ("BIZ UDPGothic", 700, "BIZUDPGothic-Bold.subset.woff2"),
]
FONT_LICENSES = [("DotGothic16", "OFL-DotGothic16.txt"), ("BIZ UDPGothic", "OFL-BIZUDPGothic.txt")]
FONT_LANGS = {"ja", "en"}


def font_css(inline):
    out = []
    for family, weight, name in FONT_FACES:
        if inline:  # 1枚の HTML：ファイルの中に入れる
            src = "data:font/woff2;base64," + base64.b64encode((FONTS / name).read_bytes()).decode("ascii")
        else:  # サイト：自分のサイトに置いた物（_headers の font-src 'self'）
            src = "/prompt-check/fonts/" + name
        out.append(f'@font-face {{ font-family: "{family}"; font-weight: {weight}; font-style: normal; font-display: swap; src: url("{src}") format("woff2"); }}\n')
    return "".join(out)


# ---- オフライン版（backlog pc-b6・v1.6.1）：1枚の HTML。外へは一切つながらない（CSP の meta）。自動アップデートは無い ----
# 作った日：SOURCE_DATE_EPOCH（Unix 時刻の秒）があればそれを日本時間の日付にする（同じ物から同じファイルを作れるように）、無ければ今日
JST = datetime.timezone(datetime.timedelta(hours=9))
BUILD_DATE = (datetime.datetime.fromtimestamp(int(os.environ["SOURCE_DATE_EPOCH"]), JST).date()
              if os.environ.get("SOURCE_DATE_EPOCH") else datetime.datetime.now(JST).date()).isoformat()
OFFLINE_NAME = "ikasumi-prompt-checkpoint-v{v}-{lang}.html"
OFFLINE_TEXT = {
    "ja": {
        "note": "オフライン版 v{v}（{d} に作成）。ネットを切っても動き、外へは一切つながりません。自動で更新されないので、最新版はサイト（https://ikasumiworks.com/prompt-check/）か、GitHub の Releases（https://github.com/ikasumi-774/ikasumi-prompt-checkpoint/releases）から落とし直してください。",
        "lic": "フォントのライセンス（SIL Open Font License 1.1）",
    },
    "en": {
        "note": "Offline version v{v} (built {d}). It works with the network off and never connects anywhere. It does not update itself, so download the latest version again from the site (https://ikasumiworks.com/en/prompt-check/) or from the GitHub Releases (https://github.com/ikasumi-774/ikasumi-prompt-checkpoint/releases).",
        "lic": "Font licenses (SIL Open Font License 1.1)",
    },
    **{l: {"note": SITE_JSON[l]["offline_note"], "lic": ""} for l in I18N_LANGS},
}
# v1.8.0：オフライン版（DL版）の保存のボタンとソースコードへのリンク。page.*.html の {{DL_BOX}}（確認の欄の上）に入る
DL_TEXT = {
    "ja": {"aria": "オフライン版とソースコード", "button": "オフライン版（DL版）を保存", "other": "ほかの言語：",
           "summary": "オフライン版について・ファイルが元のままか確かめる",
           "about": "1枚の HTML です。保存して開けば、ネットを切っても動きます。外へは一切つながらず、自動では更新されません。",
           "hash": "ファイルが元のままかは、SHA-256 を {sums} と比べて確かめられます（Windows の PowerShell なら <code>Get-FileHash ファイル名</code>、Mac なら <code>shasum -a 256 ファイル名</code>）。",
           "fontlic": "フォントのライセンス："},
    "en": {"aria": "Offline version and source code", "button": "Save the offline version", "other": "Other languages: ",
           "summary": "About the offline version / check that the file is unchanged",
           "about": "It is a single HTML file. Save it and open it, and it works with the network off. It never connects anywhere and does not update itself.",
           "hash": "To check that the file is unchanged, compare its SHA-256 with {sums} (PowerShell: <code>Get-FileHash file</code>, macOS: <code>shasum -a 256 file</code>).",
           "fontlic": "Font licenses: "},
    **{l: SITE_JSON[l]["dl"] for l in I18N_LANGS},
}


def offline_name(lang):
    return OFFLINE_NAME.format(v=version, lang=lang)


def dl_box(lang, mode):
    t, s = DL_TEXT[lang], SITE_TEXT[lang]
    src = f'<a class="dl-src" href="{GITHUB}" rel="noopener">{s["source"]}</a>'
    if mode != "site":
        # claude.ai の1枚とオフライン版：保存のボタンは出さない（相対の住所が切れるため）。版の番号と、サイトと GitHub へのただのリンクだけ
        return (f'  <p class="dlbox dl-plain" aria-label="{html.escape(t["aria"])}">v{version}{s["sep"]}'
                f'<a href="{SITE}{PATH[lang]}">{s["site_link"]}</a>{s["sep"]}{src}</p>\n')
    me = offline_name(lang)
    others = "・" if lang == "ja" else " · "
    other_links = others.join(f'<a href="/prompt-check/offline/{offline_name(l)}" download="{offline_name(l)}" lang="{HTML_LANG[l]}">{LANG_NAME[l]}</a>' for l in LANGS if l != lang)
    sums = '<a href="/prompt-check/offline/SHA256SUMS.txt">SHA256SUMS.txt</a>'
    lic = ""
    if lang in FONT_LANGS:
        lic = (f'<p>{t["fontlic"]}<a href="/prompt-check/fonts/OFL-DotGothic16.txt">DotGothic16</a>{s["sep"]}'
               f'<a href="/prompt-check/fonts/OFL-BIZUDPGothic.txt">BIZ UDPGothic</a>（SIL OFL 1.1）</p>'.replace("（SIL OFL 1.1）", "（SIL OFL 1.1）" if lang == "ja" else " (SIL OFL 1.1)"))
    return (f'  <section class="dlbox" aria-label="{html.escape(t["aria"])}">\n'
            f'    <p class="dl-row"><a class="dl-btn" href="/prompt-check/offline/{me}" download="{me}">{t["button"]}</a>'
            f'<span class="dl-other">{t["other"]}{other_links}</span>{src}</p>\n'
            f'    <details class="dl-details"><summary>{t["summary"]}</summary><p>{t["about"]} {t["hash"].format(sums=sums)}</p>{lic}</details>\n'
            f'  </section>\n')


def offline_csp(script):
    # スクリプトはこのファイルの中の1つだけ（ハッシュで指す）。CSS はファイルの中だけ（画面が style 属性を使うので 'unsafe-inline'）。
    # 読み込み・通信・送信の先は無し（default-src 'none'・connect-src 'none'・form-action 'none'）。フォントと画像は data: だけ
    h = base64.b64encode(hashlib.sha256(script.encode("utf-8")).digest()).decode("ascii")
    return ("default-src 'none'; script-src 'sha256-" + h + "'; style-src 'unsafe-inline'; font-src data:; img-src data:; "
            "connect-src 'none'; form-action 'none'; base-uri 'none'; object-src 'none'; frame-src 'none'; worker-src 'none'; manifest-src 'none'; media-src 'none'")


def offline_foot(lang):
    o = OFFLINE_TEXT[lang]
    out = f'    <p class="offline-dl" id="offline-note">{html.escape(o["note"].format(v=version, d=BUILD_DATE))}</p>\n'
    if lang in FONT_LANGS:
        lic = "".join(f"<h3>{name}</h3><pre>{html.escape((FONTS / f).read_text(encoding='utf-8'))}</pre>" for name, f in FONT_LICENSES)
        out += f'    <details class="font-license"><summary>{o["lic"]}</summary>{lic}</details>\n'
    return out


def src_foot(lang):
    # 1枚の物の下の欄にも GitHub へのリンク（v1.8.0）
    return f'    <p class="sitelinks"><a href="{GITHUB}" rel="noopener">{SITE_TEXT[lang]["source"]}</a></p>\n'


def template(lang):
    if lang in ("ja", "en"):
        return (SRC / f"page.{lang}.html").read_text(encoding="utf-8")
    # 中国語・韓国語：英語のページの文を、site.*.json の「page」の組で置きかえる（置きかえられない文があれば止める）
    t = (SRC / "page.en.html").read_text(encoding="utf-8")
    t = t.replace('<html lang="en">', f'<html lang="{HTML_LANG[lang]}">', 1)
    for kind, en, tr in SITE_JSON[lang]["page"]:
        if kind == "text":
            pat = re.compile(r"(>\s*)" + re.escape(en) + r"(\s*<)")
            rep = html.escape(tr, quote=False)
        else:
            attr = kind.split(":", 1)[1]
            pat = re.compile(r"(\b" + re.escape(attr) + r'=")' + re.escape(en) + r'(")')
            rep = html.escape(tr, quote=True)
        t, n = pat.subn(lambda m: m.group(1) + rep + m.group(2), t, count=1)
        if n != 1:
            raise SystemExit(f"page.en.html に置きかえる文が見つかりません（{lang}）: {en[:60]}")
    return t


def page(lang, mode):
    """mode：artifact（claude.ai・試験用の1枚）／site（ikasumiworks.com）／offline（配る1枚。CSP の meta つき）"""
    site, inline = mode == "site", mode != "site"
    script = "\n" + app if lang not in I18N_JS else "\n" + '"use strict";\n' + I18N_JS[lang] + "\n" + app
    t = template(lang)
    first = ""
    if mode == "offline":  # CSP の meta は head の一番先（ほかの読み込みより前）
        first = (f'<meta http-equiv="Content-Security-Policy" content="{offline_csp(script)}">\n'
                 '<meta http-equiv="x-dns-prefetch-control" content="off">\n'
                 '<meta name="referrer" content="no-referrer">\n'
                 '<link rel="icon" href="data:,">\n')
    t = t.replace("{{HEAD_FIRST}}", first)
    t = t.replace("{{STYLE}}", (font_css(inline) if lang in FONT_LANGS else "") + style)
    t = t.replace("{{HEAD_EXTRA}}", head_extra(lang) if site else "")
    t = t.replace("{{NAV}}", nav(lang) if site else "")
    t = t.replace("{{DL_BOX}}", dl_box(lang, mode))
    foot = ""
    if site:  # SHA-256 の説明は上の DL の欄の <details> に移した（下の欄に同じ文を二重に置かない。v1.8.0）
        foot = site_foot(lang)
    elif mode == "offline":
        foot = offline_foot(lang) + src_foot(lang)
    else:  # artifact もフォントを中に抱えるので、ライセンスの文を付ける（OFL 1.1 の条件 2）
        foot = (offline_foot(lang).split("\n", 1)[1] if lang in FONT_LANGS else "") + src_foot(lang)
    t = t.replace("{{FOOT_EXTRA}}", foot)
    if site:
        # ?v= は、新しい版を出したときにブラウザが古いスクリプトを使い続けないようにするため
        t = t.replace("{{APP}}", f'<script src="/prompt-check/app.js?v={version}"></script>')
    else:
        t = t.replace("{{APP}}", "<script>" + script + "</script>")
    if "{{" in t:  # python -O でも止まるように assert は使わない
        raise SystemExit("置きかえ忘れがあります")
    return t


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, str):
        path.write_text(data, encoding="utf-8", newline="\n")
    else:
        path.write_bytes(data)
    print("wrote", path.relative_to(ROOT))


# 絞ったときの字の一覧（fonts/chars.txt）に無い字が src/ と build.py に増えていたら止める（tools/make_fonts.py を流し直す）
# 中国語・韓国語のファイル（フォントを同梱しないページの物）は外す（v1.8.0）
NO_CHARCHECK = {*(f"i18n.{l}.js" for l in I18N_LANGS), *(f"site.{l}.json" for l in I18N_LANGS)}
covered = set((FONTS / "chars.txt").read_text(encoding="utf-8"))
used = {c for p in [*(p for p in SRC.glob("*") if p.name not in NO_CHARCHECK), pathlib.Path(__file__)] for c in p.read_text(encoding="utf-8") if c.isprintable() and not c.isspace()}
if used - covered:
    raise SystemExit("src/ か build.py に、fonts/chars.txt（フォントを絞ったときの字の一覧）に無い字があります。python tools/make_fonts.py <落としたフォントのフォルダ> を流し直してください: " + "".join(sorted(used - covered)[:40]))

write(DIST / "artifact.html", page("ja", "artifact"))
for lang in ["en", "zh", "ko"]:
    write(DIST / f"test-{lang}.html", page(lang, "artifact"))
for lang in LANGS:
    write(DIST / "site" / PATH[lang].strip("/") / "index.html", page(lang, "site"))
# サイトの app.js は4つのページで同じ物（中・韓の言葉もつなげる）
write(DIST / "site" / "prompt-check" / "app.js", '"use strict";\n' + "".join(I18N_JS[l] + "\n" for l in I18N_LANGS) + app)
for _, _, name in FONT_FACES:
    write(DIST / "site" / "prompt-check" / "fonts" / name, (FONTS / name).read_bytes())
for _, f in FONT_LICENSES:
    write(DIST / "site" / "prompt-check" / "fonts" / f, (FONTS / f).read_bytes())
sums = []
for lang in LANGS:
    name = offline_name(lang)
    data = page(lang, "offline").encode("utf-8")
    write(DIST / "offline" / name, data)
    write(DIST / "site" / "prompt-check" / "offline" / name, data)
    sums.append(f"{hashlib.sha256(data).hexdigest()}  {name}\n")
    print(f"  {name}: {len(data):,} bytes")
write(DIST / "offline" / "SHA256SUMS.txt", "".join(sums))
write(DIST / "site" / "prompt-check" / "offline" / "SHA256SUMS.txt", "".join(sums))
print("version", version, "built", BUILD_DATE)

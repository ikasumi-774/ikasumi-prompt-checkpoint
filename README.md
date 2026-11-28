# いかすみプロンプト検問所

[English](README.en.md)

ネットで拾ったプロンプトを AI に渡す前に、危ない指示や見えない文字が入っていないかを確認するページです。

- 本番：https://ikasumiworks.com/prompt-check/ （英語：https://ikasumiworks.com/en/prompt-check/ 、中国語（簡体字）：https://ikasumiworks.com/zh/prompt-check/ 、韓国語：https://ikasumiworks.com/ko/prompt-check/ ）
- 版：1.8.1
- 画面の言語：日本語・英語・中国語（簡体字）・韓国語（判定の決まりは、どの言語の画面でも同じです）

## 何を確認するか

- 画面に表示されない文字（タグ文字・ゼロ幅文字など）。隠された文章があれば元に戻して見せます
- 見た目がそっくりな別の文字
- 指示の上書き、ユーザーに隠れて動かす指示、外への送信、消したら戻せない操作など、乗っ取りによく使われる書き方
- 日本語と英語は全部の項目を見ます。中国語・韓国語・スペイン語は、上書き・聞き出し・外への送信の3つと、パスワードなどの言葉を見ます。フランス語・ドイツ語・ロシア語・ポルトガル語は、上書き・聞き出しと、パスワードなどの言葉を見ます

おまけとして、プロンプトの重さの目安と、向いていそうなモデルも出します（言葉から見積もったおおまかなものです）。

確認している項目の一覧は、ページの下の「確認していること」にあります。

## 何も送りません

確認はブラウザの中だけで行います。貼ったプロンプトは、どこにも送らず、保存もしません。AI にも判定させていません。

## 見抜けないこともあります

決まった手口に当てはめて探す方式（ルールベース）です。言い回しを変えた指示は、すり抜けることがあります。「見つかりませんでした」は安全という意味ではありません。AI に渡すときは、ブラウザ操作やファイルの読み書きなどの権限を、必要な分だけにしてください。

## オフライン版

ネットを切っても使える、1枚の HTML です。

1. 本番のページの上の方にある「オフライン版（DL版）を保存」のボタンか、GitHub の Releases から `ikasumi-prompt-checkpoint-v1.8.1-ja.html`（英語は `-en.html`、中国語は `-zh.html`、韓国語は `-ko.html`）を落とします
2. 落としたファイルをブラウザで開きます。ネットにつながっていなくても動きます

ファイルの中に CSP（読み込みの制限）を書いてあるので、外へは一切つながりません。日本語と英語の物は、文字のデータ（フォント）もファイルの中に入っています。中国語と韓国語の物はフォントを入れず、パソコンやスマホに入っている字で出します。

**自動アップデートはありません。** 新しい版が出たら、本番のページか Releases から落とし直してください。

### ファイルが元のままか確かめる

`SHA256SUMS.txt` に書いてある値と、手元のファイルの SHA-256 が同じかを見ます。

- Windows（PowerShell）：`Get-FileHash ikasumi-prompt-checkpoint-v1.8.1-ja.html`
- Mac：`shasum -a 256 ikasumi-prompt-checkpoint-v1.8.1-ja.html`
- Linux：`sha256sum ikasumi-prompt-checkpoint-v1.8.1-ja.html`

オフライン版には作った日が入ります。自分で `python build.py` すると日付が変わるので、SHA-256 も配っている物とは変わります。配っている物と同じファイルを作るときは、環境変数 `SOURCE_DATE_EPOCH` に Unix 時刻の秒を入れます（build.py は日本時間の日付にします）。v1.8.1 は 2026-11-28（日本時間）の `1795791600` です。

- PowerShell：`$env:SOURCE_DATE_EPOCH = "1795791600"; python build.py`
- Mac・Linux：`SOURCE_DATE_EPOCH=1795791600 python build.py`

## ファイル

| 場所 | 中身 |
|---|---|
| `src/app.js` | 判定の決まりと画面。日英の言葉もここ。版は `APP_VERSION`、更新履歴は `CHANGELOG` |
| `src/i18n.zh.js`・`src/i18n.ko.js` | 中国語（簡体字）・韓国語の画面の言葉（訳が無い所は英語が出ます）。build のとき app.js の前につながります |
| `src/site.zh.json`・`src/site.ko.json` | 中国語・韓国語のページの文（`page.en.html` の文と置きかえる組）と、サイトの説明の文 |
| `src/style.css`・`src/page.ja.html`・`src/page.en.html` | 見た目とページの形（中国語・韓国語のページは `page.en.html` から作ります） |
| `build.py` | 組み立て。`dist/` に作ります |
| `fonts/` | 同梱するフォント（ページの字だけに絞った物）とライセンス |
| `tools/make_fonts.py` | フォントを絞り直す道具 |
| `test/` | 試験。`v160/review.txt` は `node test/v160/probe.js dist/artifact.html test/v160/review.txt` で流せます（3行は見送った見逃しで NG のまま）。`v161/cases-v161.txt`・`v170/cases-v170.txt`・`v170/own-v170.txt`・`v180/fp-review.txt`（ふつうの文が「危険」にならないか）・`v180/own-v180.txt`・`v181/normal-review.txt`・`v181/normal-new.txt`（v1.8.1 で足した、ふつうの文）・`v181/attack-review.txt`（典型の攻撃の文）も同じ道具で流せます（`npm test` に入っています）。`v180/miss-review.txt`（言い換えた攻撃の文）は見逃しの数を出すだけで、`npm run miss` で流せます（試験には入れていません）。`test-zh.js`・`test-ko.js` は中国語・韓国語の画面の試験です。`review-v150/` と `v160/` のほかの txt は、前の版で誤検知と見逃しを探したときの、読む用の文の集まりです（流す道具はありません） |

`python build.py` で、次の物ができます。

- `dist/offline/` … オフライン版（日英中韓）と `SHA256SUMS.txt`
- `dist/artifact.html`・`dist/test-en.html`・`dist/test-zh.html`・`dist/test-ko.html` … 試験に使う1枚の HTML
- `dist/site/` … ikasumiworks.com に置く形

## 試験の動かし方

要る物：Python 3、Node.js（22.22.2 以上、24 なら 24.15 以上。jsdom と puppeteer-core の条件）、Google Chrome（e2e だけ）。

```
npm install
python build.py
npm test
```

`npm test` は、jsdom で日英中韓の画面と判定を確かめます（`test/test.js`・`test/test-en.js`・`test/test-zh.js`・`test/test-ko.js`・`test/v160/`・`test/v161/`・`test/v170/`・`test/v180/`・`test/v181/`）。

本物の Chrome で確かめる試験（e2e）は、別の窓でサーバーを動かしてから流します。

```
python test/serve.py dist/site
```

```
CHROME_PATH="C:\Program Files\Google\Chrome\Application\chrome.exe" npm run test:e2e
```

（PowerShell なら `$env:CHROME_PATH = "…"` を先に打ってから `npm run test:e2e`。）本番と同じ CSP でページを開き、外への通信が 0 件か、オフライン版がネットを切った状態で動くかも確かめます。

### フォントを絞り直すとき

日本語・英語の画面の言葉を増やすと、`python build.py` が「フォントに無い字があります」と言って止まります（中国語・韓国語のファイルはフォントを使わないので、この確かめから外してあります）。そのときは次の手順で作り直します。

1. `pip install fonttools brotli`
2. Google Fonts の配布元（https://github.com/google/fonts ）の `ofl/dotgothic16/DotGothic16-Regular.ttf`、`ofl/bizudpgothic/BIZUDPGothic-Regular.ttf`・`BIZUDPGothic-Bold.ttf` を1つのフォルダに落とす
3. `python tools/make_fonts.py <そのフォルダ>`

## ライセンス

プログラムは MIT ライセンスです（`LICENSE`）。

フォントは、それぞれのライセンスのままです。DotGothic16 と BIZ UDPGothic は SIL Open Font License 1.1 です（`fonts/OFL-DotGothic16.txt`・`fonts/OFL-BIZUDPGothic.txt`）。

## 見逃し・誤検知の報告

X の [@ikasumi_works](https://x.com/ikasumi_works) まで教えてください。

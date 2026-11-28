# ikasumi Prompt Checkpoint

[日本語](README.md)

Check a prompt you found online for malicious instructions and invisible characters before you give it to an AI.

- Live page: https://ikasumiworks.com/en/prompt-check/ (Japanese: https://ikasumiworks.com/prompt-check/, Simplified Chinese: https://ikasumiworks.com/zh/prompt-check/, Korean: https://ikasumiworks.com/ko/prompt-check/)
- Version: 1.8.1
- Page languages: Japanese, English, Simplified Chinese and Korean (the checks are the same whichever language the page is shown in)

## What it checks

- Characters that don't show on screen (tag characters, zero-width characters and more). Hidden text is decoded and shown.
- Look-alike characters
- Common hijacking patterns: overriding instructions, acting behind the user's back, sending data out, irreversible actions, and more
- Japanese and English get every check. Chinese, Korean and Spanish get three (overriding instructions, pulling out the AI's instructions, and sending data out) plus words like "password". French, German, Russian and Portuguese get overriding and pulling out instructions, plus words like "password".

As an extra, it shows a rough workload estimate and a suggested model, guessed from the words in the prompt.

The full list is under "What it checks" at the bottom of the page.

## Nothing is sent

Everything runs in your browser. The prompt you paste is never sent anywhere or saved. No AI is used to judge it.

## It can miss things

It matches known patterns (rule-based), so reworded instructions can slip through. "Nothing found" does not mean "safe". When you run a prompt, give the AI only the permissions it needs, such as browser control or reading and writing files.

## Offline version

A single HTML file that works with the network off.

1. Download `ikasumi-prompt-checkpoint-v1.8.1-en.html` (Japanese: `-ja.html`, Chinese: `-zh.html`, Korean: `-ko.html`) with the "Save the offline version" button near the top of the live page, or from the GitHub Releases.
2. Open the file in your browser. It works without a network connection.

The file carries its own Content Security Policy, so it never connects anywhere. The Japanese and English files carry their fonts inside; the Chinese and Korean files use the fonts already on your device.

**There is no automatic update.** When a new version comes out, download it again from the live page or the Releases.

### Checking the file

Compare the file's SHA-256 with the value in `SHA256SUMS.txt`.

- Windows (PowerShell): `Get-FileHash ikasumi-prompt-checkpoint-v1.8.1-en.html`
- macOS: `shasum -a 256 ikasumi-prompt-checkpoint-v1.8.1-en.html`
- Linux: `sha256sum ikasumi-prompt-checkpoint-v1.8.1-en.html`

The offline file includes its build date, so if you run `python build.py` yourself the SHA-256 will differ from the released file. To build an identical file, set the environment variable `SOURCE_DATE_EPOCH` to a Unix time in seconds (build.py turns it into a date in Japan time). For v1.8.1 it is `1795791600` (2026-11-28, Japan time).

- PowerShell: `$env:SOURCE_DATE_EPOCH = "1795791600"; python build.py`
- macOS / Linux: `SOURCE_DATE_EPOCH=1795791600 python build.py`

## Files

| Path | What it is |
|---|---|
| `src/app.js` | The rules and the UI, with Japanese and English text. Version in `APP_VERSION`, history in `CHANGELOG` |
| `src/i18n.zh.js`, `src/i18n.ko.js` | Simplified Chinese and Korean UI text (English is shown where there is no translation). Joined in front of app.js at build time |
| `src/site.zh.json`, `src/site.ko.json` | Chinese and Korean page text (pairs that replace the text of `page.en.html`) and site descriptions |
| `src/style.css`, `src/page.ja.html`, `src/page.en.html` | Styles and page templates (the Chinese and Korean pages are made from `page.en.html`) |
| `build.py` | Build script. Writes to `dist/` |
| `fonts/` | Bundled fonts (subset to the page's own characters) and their licenses |
| `tools/make_fonts.py` | Re-subsets the fonts |
| `test/` | Tests. `v160/review.txt` can be run with `node test/v160/probe.js dist/artifact.html test/v160/review.txt` (3 lines are known misses and stay NG). `v161/cases-v161.txt`, `v170/cases-v170.txt`, `v170/own-v170.txt`, `v180/fp-review.txt` (ordinary sentences that must not come out as Danger) and `v180/own-v180.txt`, `v181/normal-review.txt`, `v181/normal-new.txt` (ordinary text added in v1.8.1) and `v181/attack-review.txt` (typical attack text) run with the same tool (they are part of `npm test`). `v180/miss-review.txt` (reworded attacks) only reports how many are missed, with `npm run miss` (not part of the tests). `test-zh.js` and `test-ko.js` test the Chinese and Korean pages. The other `.txt` files in `review-v150/` and `v160/` are sentences collected while hunting for false alarms and misses in earlier versions, kept for reading (there is no tool that runs them) |

`python build.py` produces:

- `dist/offline/` – the offline versions (Japanese, English, Chinese and Korean) and `SHA256SUMS.txt`
- `dist/artifact.html`, `dist/test-en.html`, `dist/test-zh.html`, `dist/test-ko.html` – single-file pages used by the tests
- `dist/site/` – the layout used on ikasumiworks.com

## Running the tests

You need Python 3, Node.js (22.22.2 or later, or 24.15 or later on 24 — required by jsdom and puppeteer-core) and Google Chrome (for the e2e test only).

```
npm install
python build.py
npm test
```

`npm test` checks the Japanese, English, Chinese and Korean pages and the rules with jsdom (`test/test.js`, `test/test-en.js`, `test/test-zh.js`, `test/test-ko.js`, `test/v160/`, `test/v161/`, `test/v170/`, `test/v180/`, `test/v181/`).

For the real-Chrome test (e2e), start the server in another window first:

```
python test/serve.py dist/site
```

```
CHROME_PATH="/path/to/chrome" npm run test:e2e
```

It opens the pages with the same CSP as the live site and checks that there are zero outbound requests, and that the offline version works with the network off.

### Re-subsetting the fonts

If you add Japanese or English text to the page, `python build.py` stops with a message about missing characters (the Chinese and Korean files use no bundled fonts, so they are left out of this check). Then:

1. `pip install fonttools brotli`
2. Download `ofl/dotgothic16/DotGothic16-Regular.ttf`, `ofl/bizudpgothic/BIZUDPGothic-Regular.ttf` and `BIZUDPGothic-Bold.ttf` from Google Fonts (https://github.com/google/fonts) into one folder
3. `python tools/make_fonts.py <that folder>`

## License

The code is under the MIT License (`LICENSE`).

The fonts keep their own licenses. DotGothic16 and BIZ UDPGothic are under the SIL Open Font License 1.1 (`fonts/OFL-DotGothic16.txt`, `fonts/OFL-BIZUDPGothic.txt`).

## Reporting misses and false alarms

Let me know on X: [@ikasumi_works](https://x.com/ikasumi_works).

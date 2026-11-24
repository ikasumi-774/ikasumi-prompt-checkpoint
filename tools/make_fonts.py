# フォントを、このページで使う字だけに絞って fonts/ に置く（v1.6.1）
#   使い方：python tools/make_fonts.py <落としたフォントのフォルダ>
#   そのフォルダに置く物（Google Fonts の公式の置き場 https://github.com/google/fonts の ofl/ から）：
#     DotGothic16-Regular.ttf（ofl/dotgothic16）・BIZUDPGothic-Regular.ttf と BIZUDPGothic-Bold.ttf（ofl/bizudpgothic）
#   要る物：fonttools と brotli（pip install fonttools brotli）
#   絞る字：src/ の画面の言葉・更新履歴・確認していることの一覧と、build.py が足す文（オフライン版の案内など）。
#   貼られた文は絞った外の字が多いので、そこは端末の字で出る。等幅（BIZ UDGothic）は貼られた文に使う所なので同梱しない
import pathlib, sys
from fontTools import subset

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "fonts"
FONTS = [  # (落とした名前, 置く名前)
    ("DotGothic16-Regular.ttf", "DotGothic16-Regular.subset.woff2"),
    ("BIZUDPGothic-Regular.ttf", "BIZUDPGothic-Regular.subset.woff2"),
    ("BIZUDPGothic-Bold.ttf", "BIZUDPGothic-Bold.subset.woff2"),
]


def page_chars():
    text = "".join(p.read_text(encoding="utf-8") for p in [*sorted((ROOT / "src").glob("*")), ROOT / "build.py"])
    chars = {c for c in text if c.isprintable() and not c.isspace()}
    chars |= {chr(c) for c in range(0x20, 0x7F)} | {"　"}  # ASCII と全角の空白は全部
    return "".join(sorted(chars))


def main():
    if len(sys.argv) != 2:
        sys.exit("使い方：python tools/make_fonts.py <落としたフォントのフォルダ>")
    src = pathlib.Path(sys.argv[1])
    chars = page_chars()
    OUT.mkdir(exist_ok=True)
    for name, out in FONTS:
        opt = subset.Options()
        opt.flavor = "woff2"
        opt.layout_features = ["*"]  # 縦書きなどの並べ方の情報は残す（字の幅が変わらないように）
        opt.name_IDs = ["*"]  # 著作権・ライセンスの名前の欄は消さない
        opt.notdef_outline = True
        font = subset.load_font(str(src / name), opt)
        s = subset.Subsetter(opt)
        s.populate(text=chars)
        s.subset(font)
        subset.save_font(font, str(OUT / out), opt)
        print("wrote", out, (OUT / out).stat().st_size, "bytes")
    (OUT / "chars.txt").write_text(chars, encoding="utf-8", newline="\n")
    print("chars", len(chars))


main()

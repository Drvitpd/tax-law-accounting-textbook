#!/usr/bin/env python3
"""สร้างเว็บใน docs/ จากแอปรายบทใน site/src/ และค่าแบรนด์ใน site/brand.json
ใช้: python3 site/build_site.py [ไฟล์รหัส.json]
รหัสเข้าแอปรายบท (รูป NM+เลขบท+อักษร 4 ตัว) เก็บนอก repository เท่านั้น ค่าเริ่มต้น ../taxlaw_private/codes.json
แต่ละบทเข้ารหัสด้วย mkgate.js (สกิล chapter-app-access-code) ฉบับไม่เข้ารหัสอยู่ในโฟลเดอร์ unlocked/ ข้างไฟล์รหัส
"""
import html, json, pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE, DOCS = ROOT / "site", ROOT / "docs"
B = json.loads((SITE / "brand.json").read_text(encoding="utf-8"))
# สีหัวแอปตามปกที่ผู้แต่งอนุมัติ (brand.json ที่รากคลัง เขียนจากสคริปต์ปก)
K = json.loads((ROOT / "brand.json").read_text(encoding="utf-8"))
APP_ACCENT, APP_ACCENT_DARK, APP_SOFT, APP_BG = "#8C2A44", "#E8899E", "#F6E6EA", "#FBF6F7"
CODES_FILE = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ROOT.parent / "taxlaw_private" / "codes.json")
CODES = json.loads(CODES_FILE.read_text(encoding="utf-8"))
UNLOCKED = CODES_FILE.parent / "unlocked"
MKGATE = next(pathlib.Path("/root/.claude/skills").glob("**/chapter-app-access-code/scripts/mkgate.js"), None)
PREFIX = "NM"
AUTH_NW = ('<span class="nw">ดร.วิทยา อรุณศิริเพ็ชร</span> <span class="nw">อ.พงษ์ธร ดวงปัญญา</span> '
           'และ <span class="nw">อ.วิไล วัชรชัยสิริกุล</span>')
FORM = "https://docs.google.com/forms/d/e/1FAIpQLSdFnfwF4SR-i1ue095yBz7EhTRbAKt2BgUhfdGFSJ7q63MOrw/viewform"
GATE_SUP = ('<p class="sup" style="margin:10px 0 0;font-size:.92rem;text-align:center">'
            '<a href="support/" style="display:inline-block;padding:10px 8px;color:var(--accent);font-weight:700">เปิดแอปไม่ได้หรือพบข้อผิดพลาด แจ้งปัญหา</a></p>')
PAGE_CSS = (":root{--bg:#f3f5f7;--paper:#fff;--ink:#15233a;--muted:#5a6678;--line:#d5dbe3;--accent:#8C2A44;--accent-soft:#F6E6EA;--warn:#a86a12;--warn-soft:#f7ecd9;color-scheme:light}"
  "@media (prefers-color-scheme:dark){:root{--bg:#0f1620;--paper:#17212d;--ink:#e6ebf2;--muted:#9aa6b6;--line:#2c3a4a;--accent:#E8899E;--accent-soft:#3a1a23;--warn:#e2a54a;--warn-soft:#3a2c14;color-scheme:dark}}"
  "*{box-sizing:border-box}html,body{margin:0}"
  "body{background:var(--bg);color:var(--ink);font-family:'Noto Sans Thai',system-ui,sans-serif;line-height:1.65}"
  "main{max-width:860px;margin:0 auto;padding:24px 16px 48px;display:grid;gap:18px}"
  "header{background:linear-gradient(90deg,#5C1B2E,#280A14);color:#fff;border-radius:10px;padding:20px;border-bottom:5px solid #E8731B}"
  "header p{margin:0;color:#F3E1E6}"
  ".brand{display:inline-block;background:#fff;border-radius:8px;padding:4px 8px;margin-bottom:12px}.brand img{height:48px;width:auto;max-width:100%;display:block}"
  "h1{font-family:'Noto Serif Thai',Georgia,serif;font-size:1.6rem;line-height:1.3;margin:0 0 6px}"
  "h2{font-family:'Noto Serif Thai',Georgia,serif;font-size:1.2rem;margin:0 0 10px}h3{font-size:1rem;margin:14px 0 4px}"
  "section{background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:20px;min-width:0}"
  "section p{margin:0 0 10px}ul{margin:0 0 10px;padding-left:20px}"
  "a{color:var(--accent)}.nav{font-size:.92rem}.nav a{font-weight:700;text-decoration:none}"
  ".btn{display:inline-block;background:var(--accent);color:#fff;font-weight:700;text-decoration:none;padding:10px 18px;border-radius:8px}"
  "@media (prefers-color-scheme:dark){.btn{color:#17212d}}"
  ".small{font-size:.88rem;color:var(--muted)}.url{overflow-wrap:anywhere;word-break:break-all}"
  ".warn{border-left:3px solid var(--warn);background:var(--warn-soft);padding:6px 10px;border-radius:0 6px 6px 0;font-weight:700}"
  ".xlabel{font-size:.85rem;color:var(--muted);margin:0 0 4px}"
  ".xscroll{overflow-x:auto;-webkit-overflow-scrolling:touch;border:1px solid var(--line);border-radius:8px}"
  "table{border-collapse:collapse;min-width:900px;width:100%;font-size:.9rem}"
  "th{background:var(--accent-soft);text-align:left;white-space:nowrap}th,td{padding:6px 8px;border-bottom:1px solid var(--line);vertical-align:top}"
  "td.empty{text-align:left;color:var(--muted)}.nw{white-space:nowrap}"
  "footer{font-size:.85rem;color:var(--muted)}")
LOGO_RE = re.compile(r'<svg class="logo".*?</svg><span class="tax">TAX</span>', re.S)
CSS = ("<style>header img.logo{height:52px;width:auto;max-width:100%}"
       "@media (max-width:480px){header img.logo{height:40px}}"
       ".atx-nav{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:.9rem;margin:0 0 6px}"
       ".atx-nav a{color:var(--accent,#F26B21);font-weight:700;text-decoration:none}"
       ".atx-nav a:hover{text-decoration:underline}"
       f":root{{--accent:{APP_ACCENT};--accent-soft:{APP_SOFT};--bg:{APP_BG}}}"
       f"header{{background:linear-gradient(90deg,{K['cover_bg_top']},{K['cover_bg_bottom']});color:#fff;border-bottom:5px solid {K['accent']}}}"
       "header img.logo{background:#fff;border-radius:8px;padding:4px 8px}"
       "header h1{color:#fff}header p{color:#F3E1E6}</style>")


def title_of(s):
    m = re.search(r"<h1>([^<]+)", s)
    t = html.unescape(m.group(1)).strip() if m else ""
    return re.sub(r"^แอปประจำบทที่\s*\d+\s*·?\s*", "", t)


def build():
    pages = sorted((SITE / "src").glob("ch*.html"))
    nums = [int(p.stem[2:]) for p in pages]
    chapters, errors = [], []
    for i, p in enumerate(pages):
        n, s = nums[i], p.read_text(encoding="utf-8")
        s, k = LOGO_RE.subn(f'<img class="logo" src="{B["logo"]}" alt="{B["logo_alt"]}">', s)
        for name, cnt in (("โลโก้หัวแอป", k), ("</head>", s.count("</head>")), ("<main>", s.count("<main>"))):
            if cnt != 1:
                errors.append(f"{p.name}: {name} พบ {cnt} ครั้ง")
        s = s.replace("</head>", f'{CSS}\n</head>', 1)
        links = ['<a href="./">สารบัญแอปประจำเล่ม</a>']
        tail = '<a href="support/">แจ้งปัญหา</a>'
        if i > 0:
            links.append(f'<a href="ch{nums[i-1]:02d}.html">บทที่ {nums[i-1]}</a>')
        if i < len(pages) - 1:
            links.append(f'<a href="ch{nums[i+1]:02d}.html">บทที่ {nums[i+1]}</a>')
        s = s.replace("<main>", '<main>\n<div class="atx-nav" role="navigation" aria-label="นำทาง">' + " · ".join(links + [tail]) + "</div>", 1)
        t = title_of(s)
        chapters.append((n, t))
        code = CODES.get(f"{n:02d}")
        if not code or not MKGATE:
            errors.append(f"{p.name}: ไม่มีรหัสบทหรือไม่พบ mkgate.js"); continue
        UNLOCKED.mkdir(exist_ok=True)
        src = UNLOCKED / f"ch{n:02d}.html"
        src.write_text(s, encoding="utf-8")
        out = DOCS / f"ch{n:02d}.html"
        subprocess.run(["node", str(MKGATE), str(src), str(out), code, str(n), t, B["book"], PREFIX], check=True)
        g = out.read_text(encoding="utf-8").replace('alt="Dr.VIT &amp; PD" src=""', f'alt="{html.escape(B["logo_alt"])}" src="{B["logo_stacked"]}"', 1)
        g = re.sub(r"(:root\{[^}]*--accent:)#[0-9A-Fa-f]{6}", rf"\g<1>{APP_ACCENT}", g, count=1)
        g = re.sub(r"(prefers-color-scheme:dark\)\{:root\{[^}]*--accent:)#[0-9A-Fa-f]{6}", rf"\g<1>{APP_ACCENT_DARK}", g, count=1)
        g = g.replace("Anuphan", "Sarabun")
        g = g.replace("© 2569 ดร.วิทยา อรุณศิริเพ็ชร และ อาจารย์พงษ์ธร ดวงปัญญา", "© 2569 " + AUTH_NW.replace('class="nw"', 'style="white-space:nowrap"'), 1)
        anchor = '<div class="err" id="e"></div>'
        if g.count(anchor) != 1:
            errors.append(f"{p.name}: จุดใส่ลิงก์แจ้งปัญหาในหน้าใส่รหัส พบ {g.count(anchor)} ครั้ง")
        g = g.replace(anchor, anchor + GATE_SUP, 1)
        g = g.replace('</style>', '@media (prefers-color-scheme:dark){button,.chno{color:#1B1013}.err{color:#F2B8B5}}</style>', 1)
        out.write_text(g, encoding="utf-8")
    if errors:
        print("\n".join(errors)); sys.exit(1)
    (DOCS / "gate.js").unlink(missing_ok=True)
    rows = "\n".join(f'<li><a href="ch{n:02d}.html"><span class="no">บทที่ {n}</span><span class="t">{html.escape(t)}</span></a></li>'
                     for n, t in chapters)
    idx = (SITE / "index.template.html").read_text(encoding="utf-8")
    for k, v in {"__ROWS__": rows, "__LOGO__": B["logo"], "__ALT__": B["logo_alt"], "__SERIES__": B["series"],
                 "__BOOK__": B["book"], "__AUTHOR__": AUTH_NW.replace('class="nw"', 'style="white-space:nowrap"')}.items():
        idx = idx.replace(k, v)
    (DOCS / "index.html").write_text(idx, encoding="utf-8")
    for name in ("support", "errata"):
        pg = (SITE / "pages" / f"{name}.html").read_text(encoding="utf-8")
        for k, v in {"__CSS__": PAGE_CSS, "__LOGO__": B["logo"], "__ALT__": html.escape(B["logo_alt"]), "__SERIES__": html.escape(B["series"]),
                     "__BOOK__": B["book"], "__AUTHOR__": AUTH_NW, "__FORM__": FORM}.items():
            pg = pg.replace(k, v)
        (DOCS / name).mkdir(exist_ok=True)
        (DOCS / name / "index.html").write_text(pg, encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    import qrcode
    (DOCS / "qr").mkdir(exist_ok=True)
    for n, _ in chapters:
        qrcode.make(f'{B["site_url"]}ch{n:02d}.html', border=1).save(DOCS / "qr" / f"ch{n:02d}.png")
    qrcode.make(B["site_url"], border=1).save(DOCS / "qr" / "index.png")
    print("สร้างแล้ว", len(chapters), "บท:", ", ".join(str(n) for n, _ in chapters))


if __name__ == "__main__":
    build()

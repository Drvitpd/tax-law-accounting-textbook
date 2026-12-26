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
        if i > 0:
            links.append(f'<a href="ch{nums[i-1]:02d}.html">บทที่ {nums[i-1]}</a>')
        if i < len(pages) - 1:
            links.append(f'<a href="ch{nums[i+1]:02d}.html">บทที่ {nums[i+1]}</a>')
        s = s.replace("<main>", '<main>\n<div class="atx-nav" role="navigation" aria-label="นำทาง">' + " · ".join(links) + "</div>", 1)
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
        g = g.replace("© 2569 ดร.วิทยา อรุณศิริเพ็ชร และ อาจารย์พงษ์ธร ดวงปัญญา", "© 2569 " + B["author"], 1)
        out.write_text(g, encoding="utf-8")
    if errors:
        print("\n".join(errors)); sys.exit(1)
    (DOCS / "gate.js").unlink(missing_ok=True)
    rows = "\n".join(f'<li><a href="ch{n:02d}.html"><span class="no">บทที่ {n}</span><span class="t">{html.escape(t)}</span></a></li>'
                     for n, t in chapters)
    idx = (SITE / "index.template.html").read_text(encoding="utf-8")
    for k, v in {"__ROWS__": rows, "__LOGO__": B["logo"], "__ALT__": B["logo_alt"], "__SERIES__": B["series"],
                 "__BOOK__": B["book"], "__AUTHOR__": B["author"]}.items():
        idx = idx.replace(k, v)
    (DOCS / "index.html").write_text(idx, encoding="utf-8")
    (DOCS / ".nojekyll").write_text("", encoding="utf-8")
    import qrcode
    (DOCS / "qr").mkdir(exist_ok=True)
    for n, _ in chapters:
        qrcode.make(f'{B["site_url"]}ch{n:02d}.html', border=1).save(DOCS / "qr" / f"ch{n:02d}.png")
    qrcode.make(B["site_url"], border=1).save(DOCS / "qr" / "index.png")
    print("สร้างแล้ว", len(chapters), "บท:", ", ".join(str(n) for n, _ in chapters))


if __name__ == "__main__":
    build()

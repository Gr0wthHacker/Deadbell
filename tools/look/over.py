"""Draws saved page HTML over a saved game frame, so the play screen can be looked at without a browser. python over.py DIR W H names..."""
import sys, re, os, warnings
warnings.filterwarnings("ignore")
from weasyprint import HTML
import pymupdf
from PIL import Image
d, W, H, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
root = os.path.join(os.path.dirname(__file__), "../..")
css = open(root + "/src/ui/kit.css").read() + "".join(open(root + f"/src/ui/{f}.css").read() for f in ("look", "look-ride", "look-gear", "look-guild")) + open(root + "/src/ui/hud.css").read()
css = re.sub(r"@import[^;]+;", "", css)
css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
V = {m[1]: m[2].strip() for m in re.finditer(r"--([\w-]+):\s*([^;}]+)[;}]", css)}
V["t"] = "1"; V["b"] = "1"; V["k"] = "1"
land = W > H
if land:
    m = re.search(r"@media \(min-aspect-ratio: 1/1\) \{(.*?\})\s*\}", css, re.S); css = css.replace(m[0], m[1])
css = re.sub(r"@media[^{]+\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", css)
css = re.sub(r"@keyframes[^{]+\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", css)
css = re.sub(r"animation[^;:]*:[^;}]+", "", css)
css = css.replace('url("/assets', f'url("file://{os.path.abspath(root)}/public/assets')
def px(v):
    v = v.strip(); m = re.fullmatch(r"(-?[\d.]+)(px|vw|vh|dvh|)", v)
    if not m: return None
    return float(m[1]) * {"px": 1, "": 1, "vw": W / 100, "vh": H / 100, "dvh": H / 100}[m[2]]
def ev(c):
    for _ in range(12):
        n = re.sub(r"env\([^(),]+,\s*([^()]+)\)", r"\1", c)
        n = re.sub(r"var\(--([\w-]+)(?:,\s*([^()]*(?:\([^()]*\))?[^()]*))?\)", lambda m: V.get(m[1], m[2] or "0") if m[1] not in ("fam", "tier", "p") else (m[2] or "0"), n)
        def f(m):
            a = [px(x) for x in m[2].split(",")]
            return m[0] if None in a else f"{(min if m[1]=='min' else max)(a):.1f}px"
        n = re.sub(r"\b(min|max)\(([^()]+)\)", f, n)
        def g(m):
            e = re.sub(r"(-?[\d.]+)(px|vw|vh|dvh)", lambda q: str(px(q[0])), m[1])
            try: r = eval(e, {}, {})
            except Exception: return m[0]
            return f"{r:.2f}px" if re.search(r"px|vw|vh", m[1]) else f"{r:.3f}"
        n = re.sub(r"calc\(([^()]+)\)", g, n)
        if n == c: break
        c = n
    return re.sub(r"([\d.]+)(d?vh|vw)\b", lambda q: f"{px(q[0]):.1f}px", c)
fonts = os.path.abspath(root + "/node_modules/@fontsource")
face = "".join(f"@font-face{{font-family:'{n}';font-weight:{w};src:url('file://{fonts}/{n.lower().replace(' ','-')}/files/{n.lower().replace(' ','-')}-latin-{w}-normal.woff2')}}" for n, w in [("Bitter", 700), ("Barlow", 500), ("Barlow", 600), ("Barlow", 700), ("Barlow Condensed", 600), ("Barlow Condensed", 700)])
css = ev(css).replace("position: fixed", "position: absolute")
css = re.sub(r"(^|[\s,}>])button\b", r"\1xb", css)
page = f"@page{{size:{W}px {H}px;margin:0}}html,body{{margin:0;height:{H}px}}[hidden]{{display:none!important}}#ui,#play{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;overflow:hidden}}#ui{{background:#0e1718}}#ui.clear{{background:none}}#toast,#load,#view{{display:none}}.pad{{display:none}}xb{{display:block}}"
ims = []
for name in names:
    h = open(f"{d}/{name}.html").read()
    h = re.sub(r"<canvas[^>]*></canvas>", "", h)
    for t in ("hp", "xp"): pass
    h = h.replace("<button", "<xb").replace("</button>", "</xb>").replace("currentColor", "#f2e8d8").replace('class="a"', 'stroke="#d99a4e"')
    h = ev(h).replace('src="assets', f'src="file://{os.path.abspath(root)}/public/assets')
    h = re.sub(r'class="cd">', 'class="cd" fill="none" stroke-width="5">', h).replace('class="tr" cx', 'stroke="#4b5a5a" cx').replace('class="fg" cx', 'stroke="#d99a4e" cx')
    doc = pymupdf.open(stream=HTML(string=f"<!doctype html><meta charset=utf-8><style>{face}{css}{page}</style><body>{h}</body>").write_pdf())
    p = doc[0].get_pixmap(matrix=pymupdf.Matrix(4 / 3 * 1.5, 4 / 3 * 1.5), alpha=True)
    ui = Image.frombytes("RGBA", (p.width, p.height), p.samples)
    bg = Image.open(f"{d}/{name}.png").convert("RGBA").resize(ui.size)
    bg.alpha_composite(ui); ims.append(bg.convert("RGB"))
w, hh = ims[0].size; s = Image.new("RGB", ((w + 10) * len(ims), hh))
for i, im in enumerate(ims): s.paste(im, (i * (w + 10), 0))
s.save(f"{d}/ui.png"); print(s.size)

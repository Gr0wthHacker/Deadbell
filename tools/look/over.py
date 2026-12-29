"""Draws saved page HTML over a saved game frame, so the play screen can be looked at without a browser. python over.py DIR W H names..."""
import sys, re, os, json, warnings
warnings.filterwarnings("ignore")
from weasyprint import HTML
import pymupdf
from PIL import Image
d, W, H, names = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]
root = os.path.join(os.path.dirname(__file__), "../..")
css = open(root + "/src/ui/kit.css").read() + "".join(open(root + f"/src/ui/{f}.css").read() for f in ("look", "look-ride", "look-gear", "look-guild", "look-book", "look-guide", "look-shop", "look-store", "look-bench", "look-sides", "look-ringers", "look-map", "look-home", "look-win", "look-press", "look-crew", "look-deep")) + open(root + "/src/ui/hud.css").read()
css = re.sub(r"@import[^;]+;", "", css)
css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
OWN = ("g1", "g2", "edge", "fam", "tier", "p", "ink", "muted", "print2", "tint", "pi", "pa", "pb")  # set again further down the page: left to the cascade
def yes(q):
    """does this window match a media query"""
    for part in q.split(" and "):
        m = re.search(r"\((min|max)-(aspect-ratio|width|height):\s*([\d./]+)", part)
        if not m: return False
        v = eval(m[3]); have = {"aspect-ratio": W / H, "width": W, "height": H}[m[2]]
        if (have < v) if m[1] == "min" else (have > v): return False
    return True
css = re.sub(r"@media\s*([^{]+)\{((?:[^{}]*\{[^{}]*\})*)[^{}]*\}", lambda m: m[2] if yes(m[1]) else "", css)
V = {m[1]: m[2].strip() for r in re.finditer(r":root\s*\{([^}]*)\}|\.hud \{([^}]*)\}", css) for m in re.finditer(r"--([\w-]+):\s*([^;}]+)(?:;|$)", (r[1] or r[2]).strip())}
V["t"] = "1"; V["b"] = "1"; V["k"] = "1"
V["t"] = os.environ.get("TEXT", "1"); V["b"] = os.environ.get("BTN", "1"); KEYS = bool(os.environ.get("MOUSE"))
css = re.sub(r"@keyframes[^{]+\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}", "", css)
css = re.sub(r"animation[^;:{}]*:[^;}]+", "", css)
css = css.replace('url("/assets', f'url("file://{os.path.abspath(root)}/public/assets')
def px(v):
    v = v.strip(); m = re.fullmatch(r"(-?[\d.]+)(px|vw|vh|dvh|)", v)
    if not m: return None
    return float(m[1]) * {"px": 1, "": 1, "vw": W / 100, "vh": H / 100, "dvh": H / 100}[m[2]]
def ev(c):
    for _ in range(12):
        n = re.sub(r"env\([^(),]+,\s*([^()]+)\)", r"\1", c)
        n = re.sub(r"var\(--([\w-]+)(?:,\s*([^()]*(?:\([^()]*\))?[^()]*))?\)", lambda m: m[0] if m[1] in OWN else V.get(m[1], m[2] or "0"), n)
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
css = ev(css).replace("position: fixed", "position: absolute; margin-left: -@LEFTpx !important; margin-right: -@RIGHTpx !important")
INNER = min(560, W) - 48
def cols(m):
    k = px(m[1]) or 100
    return f"repeat({max(1, min(8, int((INNER + 6) // (k + 6))))}, minmax(0, 1fr))"
css = re.sub(r"repeat\(auto-fi[lt]+, minmax\((?:max\()?([\d.]+px)[^)]*\)?,?\s*1fr\)\)", cols, css)
css = re.sub(r"(^|[\s,}>])button\b", r"\1xb", css)
page = f"@page{{size:{W}px {H}px;margin:0}}html,body{{margin:0;height:{H}px}}[hidden]{{display:none!important}}#ui,#play{{position:absolute;left:0;top:0;width:{W}px;height:{H}px;overflow:hidden}}#ui{{background:#0e1718}}#ui.clear{{background:none}}#toast,#load,#view{{display:none}}.pad{{display:none}}xb{{display:block}}"
if W > H and H > 500: css += ".mk-window{position:static!important}"
if W > 560 and not os.environ.get("FREE"): css += ".scr{width:560px!important}.scr.home,.scr.see{width:460px!important}"
ims = []; rects = {}
for name in names:
    h = open(f"{d}/{name}.html").read()
    h = re.sub(r"<canvas[^>]*></canvas>", "", h)
    for t in ("hp", "xp"): pass
    h = re.sub(r'<span class="th"><img src="assets/pic/([a-z_]+)\.webp"', lambda m: m[0] if os.path.exists(f"{root}/public/assets/pic/{m[1]}.webp") else m[0].replace('class="th"', 'class="th nopic"'), h)
    h = re.sub(r'<img src="assets/pic/([a-z_]+)\.webp"[^>]*>', lambda m: m[0] if os.path.exists(f"{root}/public/assets/pic/{m[1]}.webp") else '', h)
    h = h.replace("<button", "<xb").replace("</button>", "</xb>").replace("currentColor", "#f2e8d8").replace('class="a"', 'stroke="#d99a4e"')
    h = ev(h).replace('src="assets', f'src="file://{os.path.abspath(root)}/public/assets')
    sizes = "".join(f'img[width="{a}"][height="{b}"]{{width:{a}px;height:{b}px}}' for a, b in set(re.findall(r'<img[^>]*width="(\d+)" height="(\d+)"', h)))
    h = re.sub(r'<input[^>]*type="range"[^>]*>', '<div style="height:8px;border-radius:4px;background:#0a1414;margin:18px 0"><div style="width:60%;height:8px;background:#d9a04a;border-radius:4px"></div></div>', h)
    def lay(left, right):
        c = css.replace("@LEFT", str(left)).replace("@RIGHT", str(right))
        return HTML(string=f"<!doctype html><meta charset=utf-8><style>{face}{sizes}{c}{page}</style><body><div class='{"keys" if KEYS else ""}'>{h}</div></body>").render()
    def boxes(b):
        yield b
        for k in getattr(b, "children", []) or []: yield from boxes(k)
    r = lay(0, 0); scr = next((b for b in boxes(r.pages[0]._page_box) if b.element is not None and "scr" in (b.element.get("class") or "").split()), None)
    if scr is not None and W > H: r = lay(scr.border_box_x(), max(0, W - scr.border_box_x() - scr.border_width()))
    win = next((b for b in boxes(r.pages[0]._page_box) if b.element is not None and b.element.get("data-win") is not None), None)
    if win is not None: rects[name] = [round(x, 1) for x in (win.border_box_x(), win.border_box_y(), win.border_width(), win.border_height())]
    if scr is not None and W > H:  # where the column of the screen is, so the 3D set can be framed beside it
        q = next(b for b in boxes(r.pages[0]._page_box) if b.element is not None and "scr" in (b.element.get("class") or "").split()); rects[name + ".scr"] = [round(x, 1) for x in (q.border_box_x(), q.border_box_y(), q.border_width(), q.border_height())]
    doc = pymupdf.open(stream=r.write_pdf())
    p = doc[0].get_pixmap(matrix=pymupdf.Matrix(4 / 3 * 1.5, 4 / 3 * 1.5), alpha=True)
    ui = Image.frombytes("RGBA", (p.width, p.height), p.samples)
    bg = Image.open(f"{d}/{name}.png").convert("RGBA").resize(ui.size)
    bg.alpha_composite(ui); ims.append(bg.convert("RGB"))
w, hh = ims[0].size; s = Image.new("RGB", ((w + 10) * len(ims), hh))
for i, im in enumerate(ims): s.paste(im, (i * (w + 10), 0))
s.save(f"{d}/ui.png"); print(s.size)
json.dump(rects, open(f"{d}/rects.json", "w"))

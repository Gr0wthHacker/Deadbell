import sys, glob, os, warnings
warnings.filterwarnings("ignore")
from weasyprint import HTML
import pymupdf
from PIL import Image
d = sys.argv[1]
fonts = "/home/user/deadbell/node_modules/@fontsource"
face = "".join(f"@font-face{{font-family:'{n}';font-weight:{w};src:url('file://{fonts}/{n.lower().replace(' ','-')}/files/{n.lower().replace(' ','-')}-latin-{w}-normal.woff2')}}" for n, w in [("Bitter", 700), ("Barlow", 500), ("Barlow", 600), ("Barlow", 700), ("Barlow Condensed", 600), ("Barlow Condensed", 700)])
ims = []
for f in sorted(glob.glob(d + "/*.html")):
    s = open(f).read().replace('src="assets', 'src="file:///home/user/deadbell/public/assets').replace("<style>", "<style>" + face, 1)
    pdf = HTML(string=s).write_pdf()
    doc = pymupdf.open(stream=pdf)
    pages = [doc[i].get_pixmap(matrix=pymupdf.Matrix(1.33, 1.33)) for i in range(min(2, len(doc)))]
    for i, p in enumerate(pages):
        ims.append((os.path.basename(f)[:-5] + (f" p{i+1}" if i else ""), Image.frombytes("RGB", (p.width, p.height), p.samples)))
n = 5
for k in range(0, len(ims), n):
    part = ims[k:k+n]; w, h = part[0][1].size
    sheet = Image.new("RGB", (len(part) * (w + 12), h), "#555")
    for i, (_, im) in enumerate(part): sheet.paste(im, (i * (w + 12), 0))
    sheet.save(f"{d}/sheet{k//n+1}.png"); print(f"sheet{k//n+1}", [a for a, _ in part])

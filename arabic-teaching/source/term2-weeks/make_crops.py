import os, subprocess, sys
from PIL import Image
from content import CROPS
HERE = os.path.dirname(os.path.abspath(__file__))
BOOKS = os.path.join(HERE, '..', 'books')
cache = os.path.join(HERE, 'pg'); os.makedirs(cache, exist_ok=True)
keys = sys.argv[1:] or list(CROPS)
for k in keys:
    bk, page, (x0, y0, x1, y1) = CROPS[k]
    out = os.path.join(HERE, 'crops', k + '.jpg')
    if os.path.exists(out) and not sys.argv[1:]: continue
    pdfp = page - 1 if bk == 'A' else page
    src = os.path.join(cache, f'{bk}{pdfp:03d}.png')
    if not os.path.exists(src):
        subprocess.run(['pdftoppm', '-r', '150', '-png', '-singlefile', '-f', str(pdfp), '-l', str(pdfp),
                        os.path.join(BOOKS, bk + '.pdf'), src[:-4]], check=True)
    im = Image.open(src).convert('RGB'); W, H = im.size
    im.crop((int(x0*W), int(y0*H), int(x1*W), int(y1*H))).save(out, quality=90)
    print('made', k)

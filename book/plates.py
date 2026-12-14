"""Rasterize only typeset blocks for the reflowable edition. Bleed is confined to covers."""
import pymupdf as fitz
from pathlib import Path
from PIL import Image,ImageChops
import sys,json,io
d=Path(sys.argv[1])
s=Path(__file__).resolve().parent/'src'
p=d/'plates'
p.mkdir(exist_ok=True)
doc=fitz.open(d/'gallery.pdf')
items=json.loads((d/'items.json').read_text(encoding='utf8'))
assert len(doc)==len(items)
for n,pg in enumerate(doc):
    item=items[n]
    img=pg.get_pixmap(colorspace=fitz.csGRAY).pil_image()
    x,y,z,w=ImageChops.invert(img).getbbox()
    assert z-x<=449 and w-y<660,(n,x,y,z,w)
    clip=fitz.Rect(x-1.5,y-1.5,z+1.5,w+1.5)
    zoom={'figure':2.8,'table':3.4,'display':4.0,'block':3.4}[item['kind']]
    pix=pg.get_pixmap(matrix=fitz.Matrix(zoom,zoom),clip=clip)
    pix.save(p/('%04d.png'%(n+1)))
    item.update(width=pix.width/zoom,height=pix.height/zoom)
(d/'sizes.json').write_text(json.dumps(items,ensure_ascii=False),encoding='utf8')
print('Size',sum(f.stat().st_size for f in p.glob('*.png')))
doc=fitz.open(d/'main.pdf')
for n,page in [('cover',0),('back',-2)]:  # Last page is the editable closing inscription.
 doc[page].get_pixmap(matrix=fitz.Matrix(3,3)).save(p/(n+'.png'))
for n in ['cycle']+['journey'+str(i) for i in range(1,6)]:
 with fitz.open(s/(n+'.pdf')) as art:art[0].get_pixmap(matrix=fitz.Matrix(3,3)).save(p/(n+'.png'))


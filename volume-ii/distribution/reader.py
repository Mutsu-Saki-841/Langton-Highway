"""Render one offline page, from either fresh index data or the local page."""
from pathlib import Path
import json
import re
from copy import deepcopy

HERE = Path(__file__).resolve().parent
TEMPLATE = HERE/'reader-template.html'
LOCAL = HERE.parent/'guide/read.html'
START = '<script type="application/json" id="catalogue">'


def render(data, offline=False):
    data = deepcopy(data)
    template = TEMPLATE.read_text(encoding='utf8')
    if offline:
        data['local'] = False
        data['files'] = []
        for row in data['chapters'] + data['claims']:
            row.pop('source', None)
        template = re.sub(r'<!--LOCAL-->.*?<!--ENDLOCAL-->', '', template, flags=re.S)
    book = '01-中文第二卷.pdf' if offline else '../output/pdf/volume-II.pdf'
    paper = '02-Three-Black-Cells.pdf' if offline else '../output/pdf/three-black-cells.pdf'
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('<',r'\u003c')
    return template.replace('@@BOOK@@',book).replace('@@PAPER@@',paper).replace('@@DATA@@',payload)


def offline_page():
    full = LOCAL.read_text(encoding='utf8')
    data = json.loads(full.split(START,1)[1].split('</script>',1)[0])
    if not data['local'] or len(data['claims']) != 174 or len(data['files']) != 319:
        raise ValueError('Incomplete reader')
    if render(data).strip() != full.strip():
        raise ValueError('Regenerate the reader before packing')
    return (render(data, True).rstrip()+'\n').encode('utf8')

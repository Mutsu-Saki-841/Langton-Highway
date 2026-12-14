"""Batch TeX -> native Word Office Math for inline formulas."""
from pathlib import Path
import json,subprocess,sys,zipfile,re
from lxml import etree as ET
d=Path(sys.argv[1]).resolve()
body=(d/'body.txt').read_text(encoding='utf8')
def tex(t):
 t=re.sub(r'\\(ZZ|NN|FF|key)(?![A-Za-z])',lambda m:dict(ZZ=r'\mathbb{Z}',NN=r'\mathbb{N}',FF=r'\mathcal{F}',key=r'\mathtt{01010}')[m[1]],t)
 t=re.sub(r'\\hx\{(.*?)\}',r'\\mathtt{0x\1}',t)
 t=re.sub(r'\{\\rm\s+([^{}]*)\}',r'{\\mathrm{\1}}',t)
 return t.replace(r'\leqslant',r'\leq').replace(r'\geqslant',r'\geq').replace(r'\mathbf1',r'\mathbf{1}')
body=re.sub(r'\\begin\{verbatim\}.*?\\end\{verbatim\}','',body,flags=re.S)
expr=sorted(set(re.findall(r'\$([^$]+)\$',body)))
js=json.loads(subprocess.check_output(['pandoc','-f','markdown','-t','json'],input=b'$x$'))
js['blocks']=[{'t':'Para','c':[{'t':'Math','c':[{'t':'InlineMath'},tex(v)]}]} for v in expr]
subprocess.run(['pandoc','-f','json','-o',str(d/'math.docx')],input=json.dumps(js).encode(),check=True)
with zipfile.ZipFile(d/'math.docx') as z:tree=ET.fromstring(z.read('word/document.xml'))
ns=tree.nsmap
ls=tree.findall('.//w:body/w:p',ns)
assert len(ls)==len(expr)
errors=[]
for v,p in zip(expr,ls):
 m=p.find('m:oMath',ns)
 if m is None:errors.append(v)
print(len(expr),'expressions, failures',len(errors),errors[:15])
(d/'math.json').write_text(json.dumps(expr,ensure_ascii=False),encoding='utf8')
assert not errors

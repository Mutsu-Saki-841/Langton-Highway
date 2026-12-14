"""Extract native Word text and typeset complicated blocks using the book's TeX preamble."""
from pathlib import Path
import sys,json,re,collections,subprocess,shutil,os
root=Path(__file__).resolve().parent
s=root/'src'
out=Path(sys.argv[1]).resolve()
aux=(out/'main.aux').read_text(encoding='utf8')
ref={k:v for k,v in re.findall(r'\\newlabel\{(.*?)\}\{\{(.*?)\}\{',aux)}
cites=dict(re.findall(r'\\bibcite\{(.+?)\}\{(\d+)\}',aux))
def get(n):return (s/(n.removesuffix('.tex')+'.tex')).read_text(encoding='utf8')
def expand(t):
 return re.sub(r'\\input\{(.*?)\}',lambda m:'\n'+expand(get(m[1]))+'\n',t)
def refs(t):
 t=re.sub(r'\\(?:eqref|ref)\*?\{([^}]+)\}',lambda m:'('+ref[m[1]]+')' if 'eqref' in m[0] else ref[m[1]],t)
 return re.sub(r'\\cite\{(.+?)\}',lambda m:'['+', '.join(cites[k] for k in m[1].split(','))+']',t)
main=get('main')
body=expand(main.split(r'\input{cover}')[1].split(r'\input{back}')[0])
body=refs(body)
body=re.sub(r'\\texorpdfstring\{(.*?)\}\{.*?\}',lambda m:m[1],body)
body=re.sub(r'\\begin\{verbatim\}.*?\\end\{verbatim\}|(?<!\\)%[^\n]*',lambda m:'' if m[0].startswith('%') else m[0],body,flags=re.S)
head=main.split(r'\begin{document}')[0]
pre=[head,r'\begin{document}\pagestyle{empty}\hypersetup{pageanchor=false}\setlength{\parindent}{0pt}']
items=[]
chap=0
def isolate(m):
 global chap
 v=m[0]
 if v.startswith(r'\chapter{'):
  chap+=1
  if chap==40:pre.append(r'\appendix')
  pre.append(r'\stepcounter{chapter}')
  return v
 if v.startswith(r'\begin{verbatim}'):
  return v
 mode='display'
 if v.startswith((r'\begin{figure}',r'\begin{table}')):
  mode=v[7:].split('}')[0]
  part=re.sub(r'^\\begin\{(figure|table)\}(\[.*?\])?','',v).split(r'\end{'+mode+'}')[0]
  part=part.replace(r'\caption{',r'\captionof{'+mode+'}{')
  part=r'\captionsetup{hypcap=false}'+part
 elif v.startswith((r'\begin{center}',r'\begin{flushleft}')):
  mode='block';part=v
 else:part=v
 i=len(items)+1
 pre.append(r'\typeout{PLATE '+str(i)+r'}\noindent\begin{minipage}{\linewidth}'+'\n'+part+'\n'+r'\end{minipage}\clearpage')
 items.append(dict(id=i,chap=chap,kind=mode,tex=v))
 return '\n\n@@'+str(i)+'@@\n\n'
pattern=r'\\chapter\{[^\n]*|\\begin\{(figure|table|flushleft|center|equation|align\*?|verbatim)\}.*?\\end\{\1\}|\\\[.*?\\\]'
body=re.sub(pattern,isolate,body,flags=re.S)
pre.append(r'\end{document}')
assert chap==44,chap
for k in ['tabular','array','figure','table','equation','align','cases','center']:assert r'\begin{'+k not in body,k
raw='\n'.join(pre)
gallery=out/'gallery.tex'
gallery.write_text(raw,encoding='utf8')
(out/'body.txt').write_text(body,encoding='utf8')
(out/'items.json').write_text(json.dumps(items,ensure_ascii=False,indent=1),encoding='utf8')
print('TeX blocks',len(items),collections.Counter(v['kind'] for v in items))
for f in s.glob('*.pdf'):
 if f.stem in raw:shutil.copyfile(f,out/f.name)
if '--skip' not in sys.argv:
 subprocess.run(['tectonic','-k','--keep-logs','gallery.tex'],cwd=out,check=True)
ga=(out/'gallery.aux').read_text(encoding='utf8')
issues=[(k,v,ref.get(k)) for k,v in re.findall(r'\\newlabel\{(.*?)\}\{\{(.*?)\}\{',ga) if ref.get(k)!=v]
print('Label mismatch',len(issues),issues[:8])
assert not issues


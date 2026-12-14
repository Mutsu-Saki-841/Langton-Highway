"""Render the reflowable, editable text edition. Usage in README.md."""
from pathlib import Path
from lxml import etree as et
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH as A,WD_TAB_ALIGNMENT as TAB,WD_TAB_LEADER as Leader
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.section import WD_SECTION
from docx.shared import Pt, Mm, RGBColor
from docx.oxml import OxmlElement as E
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from copy import deepcopy
import re,sys,json,zipfile,collections
d=Path(sys.argv[1]).resolve()
imgs=d/'plates'
def data(n):return json.loads((d/(n+'.json')).read_text(encoding='utf8'))
plates=data('sizes')
aux=(d/'main.aux').read_text(encoding='utf8')
ref=dict(re.findall(r'\\newlabel\{(.*?)\}\{\{(.*?)\}\{',aux))
cites=dict(re.findall(r'\\bibcite\{(.+?)\}\{(\d+)\}',aux))
with zipfile.ZipFile(d/'math.docx') as z:tr=et.fromstring(z.read('word/document.xml'))
math=dict(zip(data('math'),tr.findall('.//w:body/w:p/m:oMath',tr.nsmap)))
math.update({k.replace(r'\ ',' ').replace('~',' ').replace('\n',' '):v for k,v in list(math.items())})
t=(d/'body.txt').read_text(encoding='utf8')
t=t.replace(r'{\small\begin{verbatim}',r'\begin{verbatim}').replace(r'\end{verbatim}}',r'\end{verbatim}')
t=re.sub(r'^\{\\small\s*\n(@@\d+@@)\s*\n\}',r'\n\n\1\n\n',t,flags=re.M)
codes=re.findall(r'\\begin\{verbatim\}.*?\\end\{verbatim\}',t,flags=re.S)
code_ids=iter(range(len(codes)))
t=re.sub(r'\\begin\{verbatim\}.*?\\end\{verbatim\}',lambda m:'\n\nVERBATIM'+str(next(code_ids))+'\n\n',t,flags=re.S)
urls=dict(re.findall(r'\\newcommand\{\\(\w+)\}\{([^\}]+)\}',t))
t=t[t.index(r'\fronttitle'):]
t=re.sub(r'\\cite\[(.*?)\]\{(.*?)\}',lambda m:'['+cites[m[2]]+'，'+m[1]+']',t)
t=re.sub(r'\\newcommand[^\n]+|\\phantomsection[^\n]+|\\raggedright[^\n]+|\\setlength[^\n]+','',t)
t=re.sub(r'\\(begingroup|endgroup|selectfont|smallskip|medskip|small|noindent|hfill|mainmatter|backmatter|appendix|linespread\{.*?\})','',t)
t=re.sub(r'\\(?:begin|end)\{(?:minipage|samepage)\}(?:\{\\linewidth\})?','',t)
t=t.replace(r'{\tableofcontents}',r'\tableofcontents').replace(r'\ae\ ','æ ').replace(r'\_','_')
t=t.replace(r'\key{}','01010').replace(r'\key','01010')
t=re.sub(r'\$[^$]+\$|\\hx\{(\w+)\}',lambda m:m[0] if m[0][0]=='$' else '0x'+m[1],t)
t=t.replace(r'\par'+'\n','\n\n').replace(r'\ ',' ').replace('~',' ')
t=re.sub(r'\\end\{(lemma|cor|prop|lem|definition|thm)\}',r'\n\n',t)
t=re.sub(r'\\item(?![a-zA-Z])',lambda m:'\n\n'+m[0],t)
t=t.replace(r'\begin{thebibliography}{99}',r'\fronttitle{参考文献}').replace(r'\end{thebibliography}','')
t=re.sub(r'\\bibitem\{([^}]+)\}',lambda m:'\n\n['+cites[m[1]]+'] ',t)
dark='0A2232';sea='09676B';black='151E24'
# There are more than 1,500 plates. Keep allocation linear within this fresh document.
from docx.parts.story import StoryPart
from docx.parts.image import ImagePart
from itertools import count
from functools import lru_cache
numbering=count(1)
StoryPart.next_id=property(lambda self:next(numbering))
ImagePart.sha1=property(lru_cache(None)(ImagePart.sha1.fget))
doc=Document()
doc.core_properties.author='群星';doc.core_properties.title='兰顿蚂蚁的高速公路'
doc.core_properties.subject='有限初态、缺陷与入轨'
doc.core_properties.keywords='Langton, 高速公路, 离散动力系统, 计算机辅助证明'
doc.core_properties.comments=''; doc.core_properties.last_modified_by='群星'
def node(tagname,**a):
 x=E(tagname)
 for k,v in a.items():x.set(qn('w:'+k),str(v))
 return x
def typ(o,sz=11,cjk='宋体',latin='Times New Roman',color=black,bold=False):
 o.font.name=latin;o.font.size=Pt(sz);o.font.bold=bold;o.font.color.rgb=RGBColor.from_string(color)
 f=o._element.get_or_add_rPr().rFonts
 for k in list(f.attrib):
  if 'theme' in k.lower():f.attrib.pop(k)
 f.set(qn('w:eastAsia'),cjk)
def st(name,size,face='宋体',color=black,bold=False,space=4,lead=1.28,latin='Times New Roman'):
 s=doc.styles[name] if name in doc.styles else doc.styles.add_style(name,WD_STYLE_TYPE.PARAGRAPH)
 typ(s,size,face,latin,color,bold)
 fmt=s.paragraph_format;fmt.space_after=Pt(space);fmt.space_before=Pt(0);fmt.line_spacing=lead;fmt.widow_control=True
 prop=s._element.get_or_add_pPr()
 for tag in ['w:pBdr']:
  for e in prop.findall(qn(tag)):prop.remove(e)
 return s
st('Normal',11);st('BodyCN',11).paragraph_format.first_line_indent=Pt(22)
st('Title',29,'微软雅黑','000000',True,10)
for i,sz in enumerate([17,14,12,11],1):
 f=st('Heading '+str(i),sz,'黑体',dark if i!=2 else sea,False,8,1.22).paragraph_format
 f.keep_with_next=True;f.space_before=Pt(8 if i>1 else 0)
st('SmallLabel',9.5,'微软雅黑',sea,False,5,1.18,'Arial')
st('BookCode',9,'等线',dark,False,2,1.14,'Consolas')
st('References',10.5,'宋体',black,False,7,1.18)
st('Theorem',11.5,'黑体',sea,False,3,1.2).paragraph_format.keep_with_next=True
st('Display',10,'宋体',black,False,4,1.0)
st('Volume',22,'黑体',dark,False,12,1.2)
st('TOCentry',10.5,'宋体',dark,False,2,1.16)
st('TOCgroup',12,'黑体',sea,False,4,1.18)
sect=doc.sections[0]
sect.page_width=Mm(198);sect.page_height=Mm(276)
sect.left_margin=Mm(21.5);sect.right_margin=Mm(21.5);sect.top_margin=Mm(22);sect.bottom_margin=Mm(21)
sect.header_distance=Mm(9);sect.footer_distance=Mm(9)
def field(p,cmd,val):
 r=p.add_run();r._r.append(node('w:fldChar',fldCharType='begin'))
 c=E('w:instrText');c.set(qn('xml:space'),'preserve');c.text=' '+cmd+' ';r._r.append(c)
 r._r.append(node('w:fldChar',fldCharType='separate'));p.add_run(str(val))
 p.add_run()._r.append(node('w:fldChar',fldCharType='end'))
def para(st='Normal',a=None,new=False):
 p=doc.add_paragraph(style=st)
 if a is not None:p.alignment=a
 if new:p.paragraph_format.page_break_before=True
 return p
def txt(val,sz=11,face='宋体',co=dark,sp=0,after=5,new=False,a=None,latin='Times New Roman'):
 p=para(a=a,new=new);typ(p.add_run(val),sz,face,latin,co);p.paragraph_format.space_before=Pt(sp);p.paragraph_format.space_after=Pt(after)
 return p
def full(n):
 p=para();p.paragraph_format.line_spacing=Pt(1)
 im=p.add_run().add_picture(str(imgs/(n+'.png')),width=Mm(198),height=Mm(276))._inline
 im.tag=qn('wp:anchor')
 for k,v in {'simplePos':'0','relativeHeight':'0','behindDoc':'1','locked':'1','layoutInCell':'1','allowOverlap':'1','distT':'0','distB':'0','distR':'0','distL':'0'}.items():im.set(k,v)
 q=E('wp:simplePos');q.set('x','0');q.set('y','0');im.insert(0,q)
 for i,a in enumerate('HV'):
  q=E('wp:position'+a);q.set('relativeFrom','page');v=E('wp:posOffset');v.text='0';q.append(v);im.insert(1+i,q)
 im.insert(4,E('wp:wrapNone'));im.find(qn('wp:docPr')).set('descr','兰顿蚂蚁的高速公路　有限初态、缺陷与入轨　群星 著' if n=='cover' else '封底')
def plate(p,img,w,alt):
 sh=p.add_run().add_picture(str(imgs/(img+'.png')),width=Pt(w))
 sh._inline.find(qn('wp:docPr')).set('descr',alt[:3000])
def rich(p,tx,bold=False,mono=False):
 expr=r'\$([^$]+)\$|\\(textbf|mbox|texttt|emph|code)\{(.*?)\}|\\href\{(.*?)\}\{(.*?)\}|\\\\'
 def prose(v):
  if not v:return
  if '\\' in v:errors.append(v[:95])
  r=p.add_run(v)
  if bold:r.bold=True
  if mono:typ(r,9.5,'等线','Consolas',sea)
 pos=0
 for mo in re.finditer(expr,tx):
  prose(tx[pos:mo.start()]);pos=mo.end()
  a,b,c,e,f=mo.groups()
  if a:
   if a not in math:errors.append('Formula '+a);p.add_run(a)
   else:p._p.append(deepcopy(math[a]))
  elif b:rich(p,c,bold=b in ['textbf','emph'],mono=b in ['texttt','code'])
  elif e:
   for k,v in urls.items():e=e.replace('\\'+k,v)
   link=node('w:hyperlink');link.set(qn('r:id'),p.part.relate_to(e,RT.HYPERLINK,is_external=True));p._p.append(link)
   tmp=doc.add_paragraph();rich(tmp,f)
   for child in list(tmp._p):link.append(child)
   tmp._p.getparent().remove(tmp._p)
  else:p.add_run().add_break()
 prose(tx[pos:])
def bmark(p,tag):
 global seq
 seq+=1;p._p.insert(1,node('w:bookmarkStart',id=seq,name=tag));p._p.append(node('w:bookmarkEnd',id=seq))
def link(p,tag,label,c=sea,sz=10.5):
 l=node('w:hyperlink',anchor=tag);a=p.add_run(label);typ(a,sz,'宋体','Times New Roman',c);l.append(a._r);p._p.append(l)
errors=[];seq=0
full('cover')
txt("LANGTON'S ANT AND THE HIGHWAY",10,'等线',sea,55,22,True,latin='Arial')
para('Title').add_run('兰顿蚂蚁的高速公路')
txt('有限初态、缺陷与入轨',17);txt('群星　著',16,'楷体',dark,34,70)
plate(para('Display',A.CENTER),'cycle',410,'高速公路的一个周期')
txt('FINITE CONFIGURATIONS, DEFECTS AND HIGHWAY ENTRY',9.5,'等线',sea,84,10,latin='Arial')
txt('研究专著　　二〇二六年十二月',11)
txt('兰顿蚂蚁的高速公路',18,'黑体',dark,new=True)
txt('有限初态、缺陷与入轨',12,'宋体',sea,0,15)
txt('编著与制作',12,'黑体',sea)
for label in ['著者','主编','理论研究','数学证明','程序验证','编辑','校对','装帧设计','研究资助']:
 p=para();p.paragraph_format.tab_stops.add_tab_stop(Mm(42));p.add_run(label+'\t'+('睦之星与祥之月' if label=='研究资助' else '群星'))
ct=(Path(__file__).parent/'src/cover.tex').read_text(encoding='utf8')
for title,begin in [('关于本书','“群星”为'),('封面与分篇图','封面取全白')]:
 txt(title,12,'黑体',sea,13)
 vals=next(l for l in ct.splitlines() if l.startswith(begin))
 para('BodyCN').add_run(vals.replace(r'\,','').replace('$','').replace(r'\par',''))
 if title=='关于本书':
  p=para()
  p.paragraph_format.space_before=Pt(5)
  rich(p,r'本版专著采用 \href{https://creativecommons.org/licenses/by-nc/4.0/}{CC BY-NC 4.0}。共用插图、代码及附加授权详见\href{https://github.com/huangsiyuan841-hub/Langton-Highway/blob/main/LICENSE.md}{项目许可说明}。')
txt('电子版第一版　　2026 年 12 月',10,'宋体',sea,15)
sec=doc.add_section(WD_SECTION.NEW_PAGE)
sec.header.is_linked_to_previous=False;sec.footer.is_linked_to_previous=False
ph=sec.header.paragraphs[0];ph.style='SmallLabel';ph.add_run('兰顿蚂蚁的高速公路')
pf=sec.footer.paragraphs[0];pf.style='SmallLabel';pf.alignment=A.RIGHT;field(pf,'PAGE','1')
sec._sectPr.append(node('w:pgNumType',start=1))

titles=[]
cnt=collections.Counter()
def cn(n):
 digits='零一二三四五六七八九'
 return (('' if n<20 else digits[n//10])+'十' if n>=10 else '')+(digits[n%10] if n%10 else '')
def number(ch):return str(ch) if ch<=39 else chr(ch-40+65)
for key,title in re.findall(r'\\(fronttitle|chapter|volume)\{([^{}]+)\}',t):
 cnt[key]+=1;i=cnt[key]
 prefix=''
 if key=='chapter':prefix=('第'+cn(i)+'章' if i<=39 else '附录 '+number(i))+'　'
 if key=='volume':prefix='第'+cn(i)+'部　'
 titles.append((key+str(i),prefix+title,key=='volume'))
titlemap={a:b for a,b,_ in titles}
assert cnt['chapter']==44 and cnt['volume']==5 and cnt['fronttitle']==5,cnt
(d/'titles.json').write_text(json.dumps(titlemap,ensure_ascii=False),encoding='utf8')
page_numbers=data('tocpages') if (d/'tocpages.json').exists() else {}
def toc():
 for i,(k,title,group) in enumerate(titles):
  if i==0 or k=='volume3':
   p=para('Heading 1',new=True);p.add_run('目录' if not i else '目录　续')
  p=para('TOCgroup' if group else 'TOCentry')
  if group:p.paragraph_format.space_before=Pt(5)
  p.paragraph_format.tab_stops.add_tab_stop(Mm(151),TAB.RIGHT,Leader.DOTS)
  link(p,k,title,sea if group else dark,11.5 if group else 10.5)
  p.add_run('\t');field(p,'PAGEREF '+k+' \\h',page_numbers.get(k,1))
import hashlib
def anchor(k):return 'ref'+hashlib.sha1(k.encode()).hexdigest()[:16]
def labels(p,l):
 for v in re.findall(r'\\label\{([^}]+)\}',l):bmark(p,anchor(v))
def check(l,n):
 for v in re.findall(r'\\label\{([^}]+)\}',l):
  if v in ref and str(n)!=ref[v]:errors.append((v,n,ref[v]))
def printblock(i):
 z=plates[i-1];assert z['id']==i
 p=para('Display',A.CENTER)
 w=min(z['width'],436,565*z['width']/z['height'])
 if i==2:w=min(w,425*z['width']/z['height'])
 plate(p,'%04d'%i,w,z['tex'])
 labels(p,z['tex'])
 if z['kind']=='display':p.paragraph_format.space_after=Pt(3)
 else:p.paragraph_format.space_before=Pt(5);p.paragraph_format.space_after=Pt(7)
def breaks(m):return '\n\n'+m[0]+'\n\n'
t=re.sub(r'\\begin\{verbatim\}.*?\\end\{verbatim\}',breaks,t,flags=re.S)
t=re.sub(r'\\(?:begin|end)\{(?:enumerate|flushright|quote)\}(?:\\ttfamily)?|\\end\{proof\}|\\clearpage|\\tableofcontents',breaks,t)
t=re.sub(r'\\begin\{(?:proof|thm|lem|prop|cor|definition)\}(?:\[.*?\])?(?:\\label\{.*?\})?',breaks,t)
t=re.sub(r'\\(?:fronttitle|chapter|section|subsection|subsubsection|paragraph|volume)\{[^\n]+',breaks,t)
chap=sub=section=thm=0
counts=collections.Counter();num=[];isref=right=quote=aftereq=page=False
kinds={'thm':'定理','lem':'引理','definition':'定义','prop':'命题','cor':'推论'}
blocks=[v.strip() for v in re.split(r'\n[ \t]*\n+',t) if v.strip()]
last=None
for raw in blocks:
 lab=re.findall(r'\\label\{(.*?)\}',raw)
 v=re.sub(r'\\label\{.*?\}','',raw).strip()
 if not v:continue
 if v==r'\clearpage':page=(chap==0);continue
 if v.startswith('VERBATIM'):
  v=codes[int(v[8:])]
  buf=v.split(r'\begin{verbatim}',1)[1].split(r'\end{verbatim}')[0].strip('\n')
  p=para('BookCode');p.add_run(buf);p.paragraph_format.keep_together=True;p.paragraph_format.space_after=Pt(7);continue
 v=re.sub(r'(?<=[\u3400-\u9fff。，、；）！？])\n(?=[\u3400-\u9fff])','',v).replace('\n',' ').strip()
 if v==r'\begin{enumerate}':num.append(0);continue
 if v==r'\end{enumerate}':num.pop();continue
 if v.startswith(r'\begin{quote}'):quote=True;continue
 if v==r'\end{quote}':quote=False;continue
 if v==r'\begin{flushright}':right=True;continue
 if v==r'\end{flushright}':right=False;continue
 if v==r'\end{proof}':
  if last is not None and last.style.name not in ('Display','BookCode'):last.add_run('　□')
  continue
 if v==r'\tableofcontents':toc();continue
 h=re.fullmatch(r'\\(fronttitle|chapter|section|subsection|subsubsection|paragraph|volume)\{(.*)\}',v)
 if h:
  kind=h[1];counts[kind]+=1;idx=counts[kind];tag=kind+str(idx)
  if kind=='volume':
   title,desc,step,limits=h[2].split('}{')
   p=txt('第'+cn(idx)+'部',15,'黑体',sea,24,14,True);bmark(p,tag);labels(p,raw)
   para('Volume').add_run(title);txt(desc,13,'宋体',dark,15,88)
   plate(para('Display',A.CENTER),'journey'+str(idx),414,'全白初态，第 '+step+' 步')
   txt('全白初态　　第 '+step+' 步　　　　第 '+limits+' 章',10,'黑体',sea,7,2,False,A.CENTER)
   continue
  if kind in ['chapter','fronttitle']:
   if kind=='chapter':chap=idx;sub=section=thm=0
   p=para('Heading 1',new=tag!='fronttitle1')
   bmark(p,tag);p.add_run(titlemap[tag]);isref=h[2]=='参考文献'
  else:
   if kind=='section':section+=1;sub=0
   if kind=='subsection':sub+=1
   n=number(chap)+'.'+str(section)+('.'+str(sub) if kind=='subsection' else '')
   if kind not in ('section','subsection'):n=''
   else:check(raw,n)
   p=para({'section':'Heading 2','subsection':'Heading 3'}.get(kind,'Heading 4'));bmark(p,tag)
   rich(p,(n+'　' if n else '')+h[2])
  labels(p,raw);page=False;aftereq=False;continue
 if v.startswith(r'\begin{'):
  h=re.fullmatch(r'\\begin\{(\w+)\}(?:\[(.*)\])?',v)
  if not h:errors.append(v[:90]);continue
  p=para('Theorem');labels(p,raw)
  if h[1]!='proof':
   thm+=1;n=number(chap)+'.'+str(thm);check(raw,n)
   rich(p,kinds[h[1]]+' '+n+('　'+h[2] if h[2] else ''));p.paragraph_format.space_before=Pt(5)
  else:rich(p,h[2] or '证明')
  aftereq=True
  continue
 if v.startswith('@@'):
  assert re.fullmatch('@@[0-9]+@@',v),v
  printblock(int(v.strip('@')));aftereq=True;last=None;continue
 if v.startswith(r'\quicklink'):
  k,label=re.fullmatch(r'\\quicklink\{(.*?)\}\{(.*?)\}',v).groups()
  p=para('TOCentry');link(p,anchor(k),label);continue
 if v.startswith(r'\textbf') and v.endswith('}') and v.count('{')==1:
  txt(v[8:-1],11.5,'黑体',sea,5,3,new=page).paragraph_format.keep_with_next=True;page=False;continue
 if v.startswith(r'\item'):
  num[-1]+=1;v=str(num[-1])+'．'+v[5:].strip()
 isplain=aftereq or right or num or len(v)<16 or quote
 p=para('References' if isref else ('Normal' if isplain else 'BodyCN'),A.RIGHT if right else (A.LEFT if quote or isref else A.JUSTIFY),page)
 if isref:p.paragraph_format.keep_together=True
 if quote:p.paragraph_format.left_indent=Pt(14)
 if num:p.paragraph_format.left_indent=Pt(14*len(num))
 rich(p,v);labels(p,raw);page=False;aftereq=False;last=p
backsec=doc.add_section(WD_SECTION.NEW_PAGE)
backsec.header.is_linked_to_previous=False;backsec.footer.is_linked_to_previous=False
full('back')
ending=doc.add_section(WD_SECTION.NEW_PAGE)
# Place the three lines at page centre even in readers ignoring section vAlign.
ending.top_margin=Pt(342.5)
ending.bottom_margin=Mm(22)
closing=(Path(__file__).parent/'src/closing.tex').read_text(encoding='utf8')
lines=re.findall(r'\\closing(line|signature)\{([^{}]+)\}',closing)
assert [kind for kind,_ in lines]==['line','line','signature']
for i,(kind,line) in enumerate(lines):
 p=para(a=A.CENTER)
 p.paragraph_format.space_after=Mm((4,9,0)[i])
 p.paragraph_format.line_spacing=Pt(22 if i<2 else 18)
 typ(p.add_run(line),15 if i<2 else 13,'微软雅黑' if i<2 else '楷体',color='000000',bold=i<2)
print('book structure',counts, 'bookmarks',seq,'questions',len(errors),errors[:18])
(d/'exceptions.txt').write_text('\n'.join(map(str,errors)),encoding='utf8')
print('plates',len(doc.inline_shapes))
assert not errors,errors[:3]
assert len(doc.inline_shapes)==len(plates)+6
assert '@@' not in doc._element.xml
assert len(doc._element.xpath('//m:oMath'))==len(re.findall(r'\$([^$]+)\$',t))
doc.save(d/(sys.argv[2] if len(sys.argv)>2 else 'highway.docx'))


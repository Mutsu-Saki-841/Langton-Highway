"""Generate the Chinese window-nine diagrams with the original trajectory data.

Run python -B advance/thesis-cn/nine-figures.py. Requires ReportLab,
the three sibling ../paper/figures-nine*.py modules, their existing
../profiles/nine Python inputs and Microsoft YaHei from Windows.
Only nine-*.pdf files in this directory are written.
"""
from pathlib import Path
import sys,importlib.util
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor

def draw_all():
    for stem,functions in [
            ("figures-nine",("profiles",)),
            ("figures-nine-words",("renewal","clocks","tubes","folded","stages")),
            ("figures-nine-resources",("reversals","savings","cross","frame","cuts"))]:
        spec=importlib.util.spec_from_file_location("nine_cn_input",PAPER/(stem+".py"))
        m=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        parts=[m]
        while hasattr(parts[-1],"d"):
            parts.append(parts[-1].d)
        base=parts[-1]
        base.HERE=HERE
        alternative=label_for(base)
        for x in parts:
            x.label=alternative
        for fn in functions:
            getattr(m,fn)()

HERE=Path(__file__).resolve().parent
PAPER=HERE.parent/"paper"
for name,path in [("NineCn","msyh.ttc"),("NineCnBold","msyhbd.ttc")]:
    pdfmetrics.registerFont(TTFont(name,str(Path("C:/Windows/Fonts")/path)))

ZH={
 "A   Reversal":"A   反向",
 "Whole path":"完整分块词",
 "Middle word":"中间分块",
 "Anchor shift":"锚点位移",
 "4 units west":"向西 4 格",
 "Heading":"朝向",
 "north to south":"从北到南",
 "B   Quarter turn":"B   转直角",
 "16 units north":"向北 16 格",
 "north to west":"从北到西",
 "A   One excursion":"A   一段外出路径",
 "stem":"初始直段",
 "excursion":"外出路径",
 "B   Available turn counts":"B   转向次数的取值规模",
 "constant":"常数",
 "slope -6":"斜率 -6",
 "Least length divided by the square root of n":"最短长度与 n 的平方根之比",
 "A   Reversals in oblique coordinates":"A   斜坐标下的反向",
 "B   Bends in Cartesian coordinates":"B   直角坐标下的转弯",
 "Four reversals":"四次反向",
 "B then C between them":"相邻两次之间先 B 后 C",
 "Four bends":"四次转弯",
 "C before each bend":"每次转弯前用 C",
 "A   One hub, two loops":"A   一个公共顶点，两个环",
 "B   Sampling tokens and sampling bits":"B   按块抽样和按位抽样",
 "18 edges":"18 条边",
 "28 edges":"28 条边",
 "Final eight edges spell the marker":"最后八条边读出标记词",
 "At a new token":"从新块起点抽样",
 "At a stationary bit":"在平稳分布下按位抽样",
 "A   Cartesian anchors":"A   平面上的锚点",
 "B   Time and transverse position":"B   时间与横向位置",
 "Time lines  x + y = 4t":"等时线  x + y = 4t",
 "Integer time":"整数时间",
 "A   Sixteen expanding arms":"A   向外扩张的十六段",
 "B   Two endpoint adjustments":"B   两次调整终点",
 "exit":"出口",
 "Successive lengths from 17w to 32w":"长度从 17w 逐段增至 32w",
 "Uncorrected":"调整前",
 "Adjust":"调整",
 "duration":"时长",
 "B count":"B 块数",
 "Target":"目标",
 "Error bound":"误差界",
 "Only a bounded endpoint error is carried forward.":"每一段留给下一段的终点误差都有统一上界。",
 "A   Two clearances":"A   两端均有间隙",
 "B   Lower crossing":"B   下端相交",
 "C   Upper crossing":"C   上端相交",
 "Older arm, traced backwards":"较早的一段，逆向描出",
 "New arm":"新的一段",
 "Forbidden common anchor":"不允许的公共锚点",
 "Old":"旧段",
 "and":"和",
 "new":"新段",
 "stages advance by the same two coordinate increments.":"每阶段的两坐标增量相同。",
 "Collision":"碰撞",
 "A   Reversals in the oblique grid":"A   斜坐标网格上的反向",
 "B   Maximal limiting pairs":"B   不被支配的极限点",
 "start":"起点",
 "last B leg":"末段 B",
 "Six reversals, with a prolonged exit":"六次反向，最后加长出口段",
 "B only":"全 B",
 "C only":"全 C",
 "typical pair":"典型值",
 "A   Opposite B arms":"A   反向的两段 B",
 "B   Parallel C arms":"B   平行的两段 C",
 "Savings":"节省",
 "1 black site":"1 个黑格",
 "3 visited sites":"3 个访问格",
 "2 black sites":"2 个黑格",
 "2 visited sites":"2 个访问格",
 "Earlier only":"仅较早段",
 "Later only":"仅较晚段",
 "Shared, later white":"共有，后读白",
 "Shared, later black":"共有，后读黑",
 "A   Initial difference = -32":"A   初始差为 -32",
 "first arm":"第一段",
 "second arm":"第二段",
 "steps":"步数",
 "B   Initial difference = +32":"B   初始差为 +32",
 "A   Folding the first B line":"A   折回首段 B",
 "B   Returning from the fourth bend":"B   第四次转弯后返回",
 "B fold":"B 折回",
 "C run":"C 直段",
 "New origin at the end of the approach":"到达折回段末端后重置原点",
 "The long column leaves above the fold":"竖直长段从折回段上方离开",
 "old fold":"原折回处",
 "origin":"原点",
 "C line":"C 直段",
 "A   Relative durations 1, 2, 3, 4, 2":"A   相对时长 1、2、3、4、2",
 "B   Four extremal coordinates":"B   四个极值坐标",
 "top":"上",
 "left":"左",
 "bottom":"下",
 "right":"右",
 "tail":"尾部",
 "Ideal arms in similarity coordinates":"相似变换后的理想路径"
}

def label_for(base):
    english=base.label
    def label(x,y,text,size=8.5,colour=base.INK,bold=False,align="left"):
        key=str(text)
        if key.startswith("Mean token length  "):
            t="平均块长为 "+key.split()[-2]+" 位"
        elif key in ZH:
            t=ZH[key]
        else:
            return english(x,y,text,size,colour,bold,align)
        font="NineCnBold" if bold else "NineCn"
        size*=1.04
        width=pdfmetrics.stringWidth(t,font,size)
        lo=x-width*dict(left=0,center=.5,right=1)[align]
        if lo<-.1 or lo+width>506.1:
            raise ValueError(t,lo,width)
        base.c.setFillColor(HexColor(colour))
        base.c.setFont(font,size)
        base.c.drawString(lo,y,t)
    return label

if __name__=="__main__":
    draw_all()

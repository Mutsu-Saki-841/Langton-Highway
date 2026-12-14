"""中文两章的配图。沿用英文版经过校验的位串和图形坐标，另排中文标签。

在本目录执行 python -B front-figures.py，需要 Python 3.10 以上、ReportLab
和 Windows 微软雅黑字体。仅重建本目录下的八张 front-*.pdf。
"""
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

HERE = Path(__file__).resolve().parent
LABEL = {
    "A    Two standard periods": "（a）标准高速公路的两个周期",
    "B    One transverse pass": "（b）一次横向往返",
    "208 readings": "208 步", "250 readings": "250 步",
    "Maximum drop   9": "最大回撤 9 级", "Maximum drop   8": "最大回撤 8 级",
    "Height F": "当前高度 F", "Running maximum": "截至此时的最高点",
    "Largest drops": "回撤最大的位置",
    "A    Restrict new transverse rows": "（a）横向扩展时经过的新行",
    "B    Raise the minimum row": "（b）缩短区间后提高最小行号",
    "First arrival at q": "首次到达高度 q",
    "New": "新行", "History": "近期到访的行",
    "Transverse coordinate D": "横向坐标 D", "Upper loss": "删去末段",
    "Lower loss": "删去首段", "Rows retained": "保留区间",
    "Each trim removes one extreme": "每次缩短区间都能排除最左一行",
    "A    The 76-step crossing": "（a）长为 76 步的去程",
    "B    Landing heights at the eight cuts": "（b）逐条切线记录穿越后的高度",
    "cut number": "切线编号", "Cut": "切线", "Visits in time order": "按时间顺序记录的高度",
    "Total": "次数", "Three visits at height 1": "三次落到高度 1", "76 landings": "合计 76 次",
    "A    All attainable limit points": "（a）所有可能的极限点",
    "B    The three limiting histograms": "（b）三个顶点的回撤分布",
    "Drop 8": "回撤 8 级", "Drop 0": "回撤 0 级",
    "Drawdown in levels": "回撤级数",
    "A    Three passes of increasing width": "（a）连续三次加宽的横向往返",
    "B    One eight-row unit": "（b）一组八行中的去程与回程",
    "start": "起点", "to W": "接 W", "Outward P": "去程 P",
    "Return Q": "回程 Q", "Connectors": "转弯",
    "Eight required black inputs": "首次读到黑色的八个位置",
    "Seed A": "初态甲", "Seed B": "初态乙", "24 of 49 changes": "从 49 个位置选 24 处",
    "156 fixed black sites": "156 个固定黑格", "24 added sites": "24 个新增黑格",
    "Ant at the origin": "原点处的蚂蚁",
    "A seven-lane example with six return periods": "沿七条标准带往返铺色，再按长词回行六个周期",
    "Earlier passes": "先走的七条带", "Return periods": "回行的长周期",
    "Exit and tail": "出口和永久尾部", "Added sites": "新增黑格",
    "Two orders of the same four cluster types": "四种间距组合的两种排列",
    "35 return periods    /    k = 2050": "35 个周期，窗口长度 2050",
    "fixed": "固定", "Each point adds a black site": "每个点代表一个新增黑格",
    "Pairs give the two spacings inside a cluster": "括号内是同一组三个点之间的两个间距",
}


def render():
    spec = spec_from_file_location("frontplots", HERE.parent/"paper"/"figures-front.py")
    fig = module_from_spec(spec)
    spec.loader.exec_module(fig)
    fig.HERE = HERE
    pdfmetrics.registerFont(TTFont("FrontCN", "C:/Windows/Fonts/msyh.ttc"))
    pdfmetrics.registerFont(TTFont("FrontCNBold", "C:/Windows/Fonts/msyhbd.ttc"))
    original = fig.text
    unseen = set(LABEL)

    def localized(x, y, message, size=8.5, col=fig.INK, bold=False, align="left"):
        if message not in LABEL:
            return original(x, y, message, size, col, bold, align)
        unseen.discard(message)
        cn = LABEL[message]
        font = "FrontCNBold" if bold else "FrontCN"
        size = size * 1.06
        if message == "fixed":
            x += 1
        width = pdfmetrics.stringWidth(cn, font, size)
        l = {"left": x, "center": x-width/2, "right": x-width}[align]
        if l < 0 or l+width > fig.WID:
            raise ValueError((message, l, width))
        fig.c.setFont(font, size)
        fig.c.setFillColor(fig.HexColor(col))
        fig.c.drawString(l, y, cn)

    fig.text = localized
    for draw in (fig.records, fig.height, fig.cuts, fig.triangle,
                 fig.sweeps, fig.twins, fig.lanes, fig.clusters):
        draw()
        print(draw.__name__, "OK")
    if unseen:
        raise ValueError(unseen)


if __name__ == "__main__":
    render()

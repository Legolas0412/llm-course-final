"""Build the 5-minute course presentation from the restructured paper.

Images are taken from the paper DOCX so the slides show exactly the figures
that the paper cites. Usage:

    python3 build_pptx.py <paper.docx> <output.pptx>
"""
import io
import os
import sys
import zipfile

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

# PPT_FONT lets a machine without 微软雅黑 render a layout preview.
FONT = os.environ.get("PPT_FONT", "Microsoft YaHei")
NAVY = RGBColor(0x1F, 0x3A, 0x5F)
INK = RGBColor(0x1F, 0x29, 0x37)
GREY = RGBColor(0x6B, 0x72, 0x80)
RED = RGBColor(0xB4, 0x23, 0x18)
GREEN = RGBColor(0x1E, 0x7B, 0x4A)
PALE = RGBColor(0xF3, 0xF5, 0xF8)
PALE_RED = RGBColor(0xFD, 0xEC, 0xEA)
PALE_GREEN = RGBColor(0xE8, 0xF5, 0xEC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def set_font(font):
    """Set both Latin and East Asian typefaces; python-pptx only sets Latin."""
    font.name = FONT
    rpr = font._element
    for tag in ("a:ea", "a:cs"):
        el = rpr.find(qn(tag))
        if el is None:
            el = rpr.makeelement(qn(tag), {})
            rpr.append(el)
        el.set("typeface", FONT)

# Paper figure number -> media file inside the DOCX.
FIG = {n: f"word/media/image{n + 3}.png" for n in range(1, 14)}


def load_figures(docx_path):
    with zipfile.ZipFile(docx_path) as z:
        return {n: z.read(p) for n, p in FIG.items()}


def text(slide, x, y, w, h, lines, size=18, color=INK, bold=False,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.15):
    """lines: str or list of str / (str, dict) where dict overrides style."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    if isinstance(lines, str):
        lines = [lines]
    for i, line in enumerate(lines):
        style = {}
        if isinstance(line, tuple):
            line, style = line
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = style.get("align", align)
        p.line_spacing = spacing
        p.space_after = Pt(style.get("after", 4))
        r = p.add_run()
        r.text = line
        f = r.font
        set_font(f)
        f.size = Pt(style.get("size", size))
        f.bold = style.get("bold", bold)
        f.color.rgb = style.get("color", color)
    return box


def panel(slide, x, y, w, h, fill, line=None):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y),
                               Inches(w), Inches(h))
    s.adjustments[0] = 0.06
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1.25)
    s.shadow.inherit = False
    return s


def picture(slide, data, x, y, w, h, caption=None):
    """Fit image inside the box, centred, keeping aspect ratio."""
    iw, ih = Image.open(io.BytesIO(data)).size
    scale = min(w / iw, h / ih)
    pw, ph = iw * scale, ih * scale
    px, py = x + (w - pw) / 2, y + (h - ph) / 2
    slide.shapes.add_picture(io.BytesIO(data), Inches(px), Inches(py),
                             Inches(pw), Inches(ph))
    if caption:
        text(slide, x, y + h + 0.02, w, 0.3, caption, size=12, color=GREY,
             align=PP_ALIGN.CENTER)


def header(slide, title, kicker, page):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.18), Inches(7.5))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()
    text(slide, 0.5, 0.3, 10.5, 0.4, kicker, size=13, color=GREY)
    text(slide, 0.5, 0.62, 12.3, 0.7, title, size=28, bold=True, color=NAVY)
    text(slide, 12.2, 7.12, 0.9, 0.3, f"{page} / 8", size=11, color=GREY,
         align=PP_ALIGN.RIGHT)


def notes(slide, s):
    slide.notes_slide.notes_text_frame.text = s


def table(slide, x, y, w, rows, col_w, size=14, row_h=0.42, head_fill=NAVY):
    shape = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y),
                                   Inches(w), Inches(row_h * len(rows)))
    t = shape.table
    for j, cw in enumerate(col_w):
        t.columns[j].width = Inches(cw)
    for i, row in enumerate(rows):
        t.rows[i].height = Inches(row_h)
        for j, val in enumerate(row):
            c = t.cell(i, j)
            c.margin_left = c.margin_right = Inches(0.08)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            c.fill.fore_color.rgb = head_fill if i == 0 else (PALE if i % 2 == 0 else WHITE)
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = val
            set_font(r.font)
            r.font.size = Pt(size)
            r.font.bold = i == 0
            r.font.color.rgb = WHITE if i == 0 else INK
    return t


def case_slide(prs, figs, page, title, kicker, src, answer, extra, wrong, fixes,
               interaction, note):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    header(s, title, kicker, page)
    picture(s, figs[src], 0.4, 1.4, 3.9, 3.05, "原题")
    picture(s, figs[answer], 4.45, 1.4, 4.5, 3.05, "最终答案")
    picture(s, figs[extra[0]], 9.1, 1.4, 3.95, 3.05, extra[1])
    panel(s, 0.4, 4.95, 3.7, 2.0, PALE_RED)
    text(s, 0.6, 5.05, 3.4, 1.85,
         [("首次问题", {"bold": True, "color": RED, "size": 17})] + wrong, size=15)
    panel(s, 4.25, 4.95, 5.6, 2.0, PALE_GREEN)
    text(s, 4.45, 5.05, 5.3, 1.85,
         [("Harness 修订", {"bold": True, "color": GREEN, "size": 17})] + fixes, size=15)
    panel(s, 10.0, 4.95, 3.05, 2.0, PALE)
    text(s, 10.15, 5.05, 2.8, 1.85,
         [("拖拽取点", {"bold": True, "color": NAVY, "size": 17})] + interaction, size=15)
    notes(s, note)


def build(docx_path, out_path):
    figs = load_figures(docx_path)
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    blank = prs.slide_layouts[6]

    # 1 Title + question
    s = prs.slides.add_slide(blank)
    bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(4.6))
    bg.fill.solid()
    bg.fill.fore_color.rgb = NAVY
    bg.line.fill.background()
    text(s, 0.8, 0.9, 11.8, 0.5, "大语言模型专业课 · 期末汇报", size=16,
         color=RGBColor(0xC7, 0xD2, 0xE0))
    text(s, 0.8, 1.45, 11.8, 1.6,
         [("面向长程任务的大语言模型智能体 Harness", {"size": 36, "bold": True}),
          ("以工程制图三案例的状态记录与分层验收为例", {"size": 24})],
         color=WHITE)
    text(s, 0.8, 3.6, 11.8, 0.5, "程启航　|　深圳技术大学", size=18,
         color=RGBColor(0xC7, 0xD2, 0xE0))
    text(s, 0.8, 5.0, 2.2, 0.5, "研究问题", size=18, bold=True, color=NAVY)
    text(s, 0.8, 5.5, 11.8, 1.4,
         "在包含多个相互依赖步骤的工程制图任务中，Harness 如何通过状态记录、过程验收、"
         "错误定位和分层交付，避免模型把「表面完整但实际错误」的结果直接交付？",
         size=20, color=INK)
    notes(s, "（约 25 秒）单次生成不等于任务完成。本次汇报用三道真实工程制图题回答一个问题："
             "Harness 怎样阻止表面完整、实际错误的结果被直接交付。")

    # 2 Why engineering drawing needs a harness
    s = prs.slides.add_slide(blank)
    header(s, "工程制图：一条前错后错的依赖链", "为什么需要 Harness", 2)
    steps = ["读题图", "判断构形", "建立投影关系", "补全二维视图", "检查线型", "三维模型", "交互解释"]
    w, gap, x0 = 1.6, 0.18, 0.55
    for i, st in enumerate(steps):
        x = x0 + i * (w + gap)
        b = panel(s, x, 1.75, w, 0.9, PALE_RED if i < 2 else PALE, NAVY)
        tf = b.text_frame
        tf.text = st
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        set_font(p.runs[0].font)
        p.runs[0].font.size = Pt(16)
        p.runs[0].font.bold = True
        p.runs[0].font.color.rgb = INK
        if i < len(steps) - 1:
            a = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + w + 0.02),
                                   Inches(2.1), Inches(gap - 0.04), Inches(0.2))
            a.fill.solid()
            a.fill.fore_color.rgb = GREY
            a.line.fill.background()
    text(s, 0.55, 2.8, 12.3, 0.4, "前一步判断错了，后面的投影、线型和三维模型都会跟着错——越早的错误越隐蔽。",
         size=16, color=RED)
    panel(s, 0.55, 3.55, 6.0, 3.2, PALE)
    text(s, 0.8, 3.7, 5.6, 3.0,
         [("Harness 是什么", {"bold": True, "color": NAVY, "size": 19}),
          "围绕模型组织任务执行、状态记录、工具调用和结果验收的支撑系统。",
          "不是更长的提示词，也不是让模型多生成几次。",
          ("背景：ReAct、SWE-agent、上下文工程与长程 Harness 实践", {"size": 14, "color": GREY})],
         size=17)
    panel(s, 6.8, 3.55, 6.0, 3.2, PALE)
    text(s, 7.05, 3.7, 5.6, 3.0,
         [("它的价值", {"bold": True, "color": NAVY, "size": 19}),
          "不是让模型突然更会想象空间，而是让错误能够被：",
          ("发现 → 定位 → 记录 → 修订", {"bold": True, "size": 22, "color": GREEN}),
          ("三道题不是「超长」任务，而是长程任务中状态依赖与错误传播的缩小案例。",
           {"size": 14, "color": GREY})],
         size=17)
    notes(s, "（约 35 秒）补一道视图题，实际要走读图、构形、投影、补线、线型、三维、交互一整条链。"
             "构形一错，后面画得再工整也是错的。Harness 的作用是让错误被发现、定位、记录和修订。")

    # 3 Design
    s = prs.slides.add_slide(blank)
    header(s, "统一验收流程与三层交付", "工程制图 Harness 的设计", 3)
    picture(s, figs[1], 0.5, 1.45, 8.3, 3.6)
    text(s, 0.5, 5.15, 8.3, 1.7,
         [("两条核心规则", {"bold": True, "color": NAVY, "size": 17}),
          "题图优先：原始题图 > 使用者确认 > 跨视图对应 > 三维模型；模型或 Skill 输出只作候选。",
          "构形优先：构形未通过，不进入线型检查和页面美化。"],
         size=15)
    layers = [("第一层", "按原题排布的完整二维答案", "必需"),
              ("第二层", "可拖动三维模型 + 标准视图按钮（逐个点击核对）", "必需"),
              ("第三层", "使用者主动拖拽的取点交互（不自动播放）", "按需")]
    for i, (k, v, need) in enumerate(layers):
        y = 1.5 + i * 1.75
        panel(s, 9.1, y, 3.85, 1.55, PALE_GREEN if need == "必需" else PALE, NAVY)
        text(s, 9.3, y + 0.1, 3.5, 1.4,
             [(f"{k} · {need}", {"bold": True, "color": NAVY, "size": 18}), v], size=16)
    notes(s, "（约 45 秒）三道题用同一套九步流程。两条规则：以题图为准，构形先过再看线型。"
             "交付分三层、顺序固定：先给二维答案，再给三维模型，只在必要时给拖拽取点；三层分别验收。")

    # 4-6 Cases
    case_slide(prs, figs, 4, "案例一：相贯线补画", "三道真实案例 · 线型与作图过程错误",
               2, 3, (6, "拖拽取点页面"),
               ["· 出现多余虚线", "· 没有完整展示 45° 辅助线与重复取点"],
               ["· 固定四条相贯线：上下粗实线、中间细虚线", "· 上两条向下弯，下两条向上弯，不加任何虚线",
                "· 补出 45° 换向与 A、A″、A′ 投影关系"],
               ["需要", "拖动 A 点或角度滑块，A″、A′ 同步变化"],
               "（约 35 秒）首次结果多了虚线，也讲不清曲线怎么来。修订后把答案固定成四条线的弯向和线型表，"
               "补上 45° 换向，并提供使用者自己拖动的取点页面。")
    case_slide(prs, figs, 5, "案例二：组合体左视图补全", "三道真实案例 · 空间拓扑错误",
               7, 8, (9, "三维模型四个标准视图"),
               ["· 三角加强筋建成矩形块", "· 只展示左视图，没按原题排布"],
               ["· 列构形清单：圆角底板、两竖孔、拱形立板、横孔、三角筋",
                "· 左视图画出加强筋可见斜边；两底板孔投影重合",
                "· 主、俯、左三视图按原题位置同页展示"],
               ["不需要", "只有直线轮廓与孔的隐藏线，静态答案 + 三维模型已足够"],
               "（约 35 秒）三角筋和矩形块在主、俯视图里几乎一样，只有把左视图斜边列为检查项才能发现。"
               "修订后先列构形清单再补线，并同页展示三视图。本题不加拖拽交互。")
    case_slide(prs, figs, 6, "案例三：正五棱柱表面点投影", "三道真实案例 · 对象类别识别错误",
               10, 11, (12, "三点拖拽联动页面"),
               ["· 把五边形误判为六边形", "· 排布与点投影随之全部错误"],
               ["· 回到读图：确认直立正五棱柱", "· 固定排布：主视左上、俯视左下、侧视右上",
                "· 核对 A、B、C 所在棱面与可见性"],
               ["需要", "拖动 A′、B′、C′，俯视与侧视投影经 45° 同步移动"],
               "（约 35 秒）错误出在最前端的读图，后续产物彼此自洽，只查内部一致性甚至会通过。"
               "拦住它的是「以题图为准」。修订后固定排布、逐点核对棱面和可见性，并提供三点拖拽联动。")

    # 7 Results
    s = prs.slides.add_slide(blank)
    header(s, "0/3 → 3/3：错误被拦在交付之前", "实验结果与分析", 7)
    table(s, 0.5, 1.5, 6.3,
          [["记录项目", "首次直接生成", "Harness 修订后"],
           ["通过项目验收", "0/3", "3/3"],
           ["完整二维答案按原题排布", "未稳定满足", "3/3"],
           ["可拖动三维模型 + 视图按钮", "未作为门槛", "3/3"],
           ["拖拽取点决策", "无稳定规则", "案例一、三需要"]],
          [2.7, 1.6, 2.0], size=14, row_h=0.5)
    table(s, 7.05, 1.5, 5.8,
          [["案例", "错误类型", "出错阶段"],
           ["一", "线型与作图过程", "⑤ 线型 ⑧ 解释"],
           ["二", "空间拓扑", "② 构形"],
           ["三", "对象类别识别", "① 读图"]],
          [0.9, 2.6, 2.3], size=14, row_h=0.5)
    text(s, 7.05, 3.6, 5.8, 0.8, "错误越靠前，越不能靠最终产物的外观发现。", size=16,
         bold=True, color=NAVY)
    panel(s, 0.5, 4.35, 12.35, 2.35, PALE_RED)
    text(s, 0.75, 4.5, 11.9, 2.1,
         [("必须说明的限定", {"bold": True, "color": RED, "size": 17}),
          "· 这是同一任务的前后修订记录，不是独立随机实验；Harness 条件同时包含使用者反馈、工具支持和验收门槛。",
          "· 不能把 0/3 → 3/3 解释为模型能力或全自动成功率提升；只有三个目的性案例，未统一记录 Token、耗时与费用。",
          "· Harness 证明的是：错误能被记录、拦在交付之前、送回正确阶段，并按同一标准重新验收。"],
         size=16, spacing=1.3)
    notes(s, "（约 45 秒）首次直接生成三道都不通过，修订验收后三道都通过。三类错误分别落在依赖链的后段、"
             "中段和最前端。必须强调：这是前后修订记录，包含人工反馈，不能解释为模型能力提升。")

    # 8 Demo + conclusion
    s = prs.slides.add_slide(blank)
    header(s, "现场演示与结论", "Demo · 结论", 8)
    panel(s, 0.5, 1.5, 5.9, 4.6, PALE)
    text(s, 0.75, 1.65, 5.5, 4.4,
         [("现场演示（约 40 秒）", {"bold": True, "color": NAVY, "size": 19}),
          "1. 案例一：拖动俯视图上的 A 点，A″、A′ 同步移动",
          "2. 案例二：依次点击主视、俯视、左视、轴测按钮",
          "3. 案例三：拖动 A′、B′、C′，看 45° 深度转移",
          ("提前用各案例目录里的 start-*viewer.ps1 启动本地页面（案例一取点页为 construction.html）。",
           {"size": 14, "color": GREY}),
          ("备用：页面打不开时，直接讲第 4–6 页的截图。", {"size": 14, "color": GREY})],
         size=17, spacing=1.3)
    panel(s, 6.65, 1.5, 6.2, 4.6, PALE_GREEN)
    text(s, 6.9, 1.65, 5.8, 4.4,
         [("结论", {"bold": True, "color": GREEN, "size": 19}),
          "Harness 的价值在于保存任务状态、明确验收门槛、定位错误来源、控制交付——而不是加长提示词或让模型重复生成。",
          "二维答案、三维模型、交互解释必须分别验收。",
          "只有最终产物满足原题结构、投影关系和线型要求，任务才算完成。"],
         size=18, spacing=1.35)
    text(s, 0.5, 6.35, 12.35, 0.5, "谢谢！欢迎提问。", size=20, bold=True, color=NAVY,
         align=PP_ALIGN.CENTER)
    notes(s, "（约 45 秒）现场打开三个交互页面各演示一个动作；页面打不开就回到第 4–6 页截图。"
             "结论：Harness 的价值是状态、门槛、定位和交付控制；三层产物分别验收，满足原题才算完成。")

    prs.save(out_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])

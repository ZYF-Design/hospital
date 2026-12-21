# -*- coding: utf-8 -*-
"""生成独立的《医院门诊预约挂号系统-界面原型设计》文档（= 实训文档 3.5 节的独立版）。
内容与实训项目文档 3.5 节一致：页面清单 17 页 + 标注约定 + 7 幅原型图与标注说明 + 提示文案汇总 + 未实现项清单。
输出：docs/医院门诊预约挂号系统-界面原型设计.docx（再经 Word 导出 PDF）
"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(BASE, "docs")
PROTO = os.path.join(DOCS, "proto")
OUT = os.path.join(DOCS, "医院门诊预约挂号系统-界面原型设计.docx")

import sys
sys.path.insert(0, os.path.join(BASE, "tools"))
from proto_data import PAGE_ROWS, FIGS  # noqa: E402

BLUE = RGBColor(0x1F, 0x4E, 0x79)
DARK = RGBColor(0x1F, 0x29, 0x37)
GRAY = RGBColor(0x6B, 0x72, 0x80)
HEADER_BG = "DCE6F1"


def set_font(run, name="宋体", size=10.5, bold=False, color=None):
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    rf.set(qn("w:eastAsia"), name)
    rf.set(qn("w:ascii"), name)
    rf.set(qn("w:hAnsi"), name)


def para(doc, text="", size=10.5, bold=False, color=DARK, font="宋体", align=None,
         space_before=0, space_after=4, line=None, indent=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if line:
        pf.line_spacing = line
    if align is not None:
        p.alignment = align
    if indent:
        pf.first_line_indent = Pt(21)
    if text:
        r = p.add_run(text)
        set_font(r, font, size, bold, color)
    return p


def heading1(doc, text):
    p = para(doc, text, 16, True, DARK, "黑体", space_before=10, space_after=8)
    p.paragraph_format.keep_with_next = True
    return p


def heading2(doc, text):
    p = para(doc, text, 13, True, DARK, "黑体", space_before=12, space_after=5)
    p.paragraph_format.keep_with_next = True
    return p


def heading3(doc, text):
    p = para(doc, text, 11.5, True, DARK, "黑体", space_before=8, space_after=4)
    p.paragraph_format.keep_with_next = True
    return p


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hexcolor)
    tcPr.append(shd)


def set_cell_text(cell, text, size=9, bold=False, color=DARK, align=None, font="宋体"):
    cell.text = ""
    p = cell.paragraphs[0]
    pf = p.paragraph_format
    pf.space_before = Pt(1)
    pf.space_after = Pt(1)
    pf.line_spacing = 1.12
    pf.left_indent = Cm(0)
    pf.right_indent = Cm(0)
    pf.first_line_indent = Cm(0)
    if align is not None:
        p.alignment = align
    r = p.add_run(text)
    set_font(r, font, size, bold, color)


def add_table(doc, headers, rows, widths, size=9, align_last_left=True, center_cols=None,
              font_header=8.5, font_body=8.5, row_height=None):
    center_cols = center_cols or set()
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    mar = OxmlElement("w:tblCellMar")
    for side, wd in (("top", "15"), ("left", "60"), ("bottom", "15"), ("right", "60")):
        el = OxmlElement("w:" + side)
        el.set(qn("w:w"), wd)
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tblPr.append(mar)
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.width = Cm(widths[i])
        shade(c, HEADER_BG)
        set_cell_text(c, h, font_header, True, DARK, WD_ALIGN_PARAGRAPH.CENTER, "黑体")
    for row in rows:
        cells = t.add_row().cells
        last = len(row) - 1
        for i, v in enumerate(row):
            cells[i].width = Cm(widths[i])
            if i in center_cols:
                al = WD_ALIGN_PARAGRAPH.CENTER
            elif align_last_left and i == last:
                al = WD_ALIGN_PARAGRAPH.LEFT
            else:
                al = WD_ALIGN_PARAGRAPH.CENTER
            set_cell_text(cells[i], str(v), font_body, False, DARK, al)
            if row_height:
                trPr = t.rows[-1]._tr.get_or_add_trPr()
                trh = OxmlElement("w:trHeight")
                trh.set(qn("w:val"), str(int(row_height * 20)))
                trh.set(qn("w:hRule"), "atLeast")
                trPr.append(trh)
    for r in t.rows:
        for i, c in enumerate(r.cells):
            c.width = Cm(widths[i])
        r._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    t.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))
    return t


def caption(doc, text, before=5, after=3):
    p = para(doc, text, 10, True, DARK, "黑体", align=WD_ALIGN_PARAGRAPH.CENTER,
             space_before=before, space_after=after)
    p.paragraph_format.keep_with_next = True
    return p


def set_page_field(paragraph):
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    paragraph._p.append(fld)


def add_paragraph_bottom_border(p):
    pPr = p._p.get_or_add_pPr()
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "1F4E79")
    pbdr.append(bottom)
    pPr.append(pbdr)


doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.left_margin = Cm(2.2)
sec.right_margin = Cm(2.2)
sec.top_margin = Cm(2.3)
sec.bottom_margin = Cm(2.0)
sec.header_distance = Cm(1.4)
sec.footer_distance = Cm(1.3)

# 页眉：与实训项目文档一致的页眉文字（首页封面不显示）
sec.different_first_page_header_footer = True
hp = sec.header.paragraphs[0]
hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = hp.add_run("湖南科技职业学院软件学院项目设计文档")
set_font(r, "宋体", 9, False, GRAY)
add_paragraph_bottom_border(hp)

fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run("医院门诊预约挂号系统 · 界面原型设计　—　第 ")
set_font(r, "宋体", 8.5, False, GRAY)
set_page_field(fp)
r2 = fp.add_run(" 页")
set_font(r2, "宋体", 8.5, False, GRAY)

st = doc.styles["Normal"]
st.font.name = "宋体"
st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

# ============================ 封面 ============================
for _ in range(4):
    para(doc, "", 10.5)
para(doc, "企业应用开发实训 · 第 1 周提交产物（W1-04）", 12, False, GRAY, "黑体",
     align=WD_ALIGN_PARAGRAPH.CENTER, space_after=16)
para(doc, "医院门诊预约挂号系统", 28, True, BLUE, "黑体",
     align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)
para(doc, "界 面 原 型 设 计", 21, True, DARK, "黑体",
     align=WD_ALIGN_PARAGRAPH.CENTER, space_after=40)

info = [
    ("组    号", "第 16 组"),
    ("班    级", "软件技术2502班"),
    ("小组成员", "章钧　李昌奕　杨旺"),
    ("指导教师", "严　丹"),
    ("提交日期", "2026 年 12 月 17 日"),
]
for k, v in info:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(7)
    r1 = p.add_run(k + "：")
    set_font(r1, "宋体", 12.5, True, DARK)
    r2 = p.add_run(v)
    set_font(r2, "宋体", 12.5, False, DARK)

for _ in range(3):
    para(doc, "", 10.5)
para(doc, "本文件为界面原型设计的独立成册版本，内容与《企业应用开发实训项目文档》3.5 节一致：",
     10, False, GRAY, "宋体", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
para(doc, "页面清单 17 个页面 + 7 幅低保真线框原型图（含逐项标注说明）。",
     10, False, GRAY, "宋体", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
para(doc, "原型图为线框图，非系统运行截图；灰色色块表示本期未实现的功能。",
     10, False, GRAY, "宋体", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)

doc.add_page_break()

# ============================ 3.5 界面原型设计 ============================
heading1(doc, "3.5 界面原型设计")
para(doc, "系统界面采用轻量卡片式布局与统一蓝色主题。本节按《第1周任务与提交产物清单》模板 D 给出页面清单与 7 幅低保真原型图；"
          "原型图使用绘图工具绘制（线框图，非系统运行截图），每幅图用橙色圆标标注字段、按钮、提示文案、分页方式与状态，"
          "灰色色块表示本期未实现的功能，图幅编号与页面清单中的页面编号一一对应。",
     10.5, False, DARK, "宋体", line=1.5, indent=True, space_after=6)

heading2(doc, "3.5.1 页面清单")
para(doc, "系统按患者端、医生端、后台管理端三类角色共设计 17 个页面：患者端 10 个（P-01～P-10）、医生端 2 个（P-11～P-12）、"
          "后台管理端 5 个（P-13～P-17）；其中登录页为三类角色共用。页面编号与对应功能编号（第 2 章功能清单）通过最后一列关联。",
     10.5, False, DARK, "宋体", line=1.45, indent=True, space_after=4)
rows = [[r[0], r[1], r[3], r[4], r[5], r[6], "章钧"] for r in PAGE_ROWS]
caption(doc, "表 3.5.1　页面清单（共 17 个页面）", before=2, after=3)
add_table(doc, ["页面编号", "页面名称", "入口", "主要元素", "主要操作", "功能编号", "负责人"], rows,
          widths=[1.3, 1.65, 2.15, 3.95, 2.7, 1.45, 1.4], center_cols={0, 1, 5, 6}, font_header=8, font_body=7.8)
p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(0)
r = p.add_run("注：页面编号（P-01～P-17）与功能编号（P-01～P-05、D-01～D-04、A-01～A-06）为两套独立编号，二者以「功能编号」列关联；"
              "「患者（免登录可看）」页面由 AuthFilter 白名单放行，涉及提交的 P-06、P-09、P-10 必须登录。")
set_font(r, "宋体", 8.5, False, GRAY)

heading2(doc, "3.5.2 标注约定与图例")
legend_rows = [
    ("① 橙色圆标（1～12）", "标注序号", "与每幅图下方「标注说明」表的序号一一对应"),
    ("灰色色块", "未实现 / 后续迭代", "如微信一键登录、发票 PDF 下载、真实支付网关；本期不实现，不冒充已完成"),
    ("绿色徽标 / 绿色文字", "正常状态", "如「有号」「已缴」「正常出诊」「余号 12」"),
    ("橙色徽标 / 橙色文字", "待处理状态", "如「未缴」「待就诊」「挂号费」"),
    ("灰色徽标 / 置灰按钮", "不可用状态", "如「已约满」；已缴行的操作列显示「—」"),
    ("红色提示条", "失败 / 错误提示", "如「账号或密码错误」「该号源刚被其他患者约走」"),
]
caption(doc, "表 3.5.2　标注约定与图例", before=2, after=3)
add_table(doc, ["图例", "含义", "说明"], legend_rows, widths=[3.9, 3.4, 9.3],
          center_cols={0, 1}, align_last_left=True, font_header=8.5, font_body=8.5)

para(doc, "原型图共 7 幅，覆盖登录页（表单）、科室选择页（列表）、排班与余号页（列表 + 状态）、后台统计看板（后台管理页）、"
          "确认挂号页（详情 + 表单）、我的缴费页（列表 + 分页 + 状态）与支付确认页（表单），"
          "满足「至少登录页、一个列表页、一个表单或详情页、一个后台管理页各一幅」的要求。",
     10.5, False, DARK, "宋体", line=1.45, indent=True, space_before=4, space_after=4)

# ============================ 3.5.3 原型图 ============================
doc.add_page_break()
heading2(doc, "3.5.3 原型图（共 7 幅）")
CN = ["一", "二", "三", "四", "五", "六", "七"]
for i, fg in enumerate(FIGS):
    if i > 0:
        doc.add_page_break()
    heading3(doc, "（%s）%s %s" % (CN[i], fg["pid"], fg["name"]))
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.first_line_indent = Pt(21)
    r = p.add_run(fg["desc"])
    set_font(r, "宋体", 9.5, False, GRAY)
    pic = doc.add_paragraph()
    pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pic.paragraph_format.space_before = Pt(3)
    pic.paragraph_format.space_after = Pt(2)
    pic.paragraph_format.first_line_indent = Cm(0)
    pic.add_run().add_picture(os.path.join(PROTO, os.path.basename(fg["img"])), width=Cm(16.4))
    caption(doc, "%s　%s %s" % (fg["num"], fg["pid"], fg["name"]), before=2, after=4)
    caption(doc, "表 3.5.%d　%s 标注说明" % (i + 3, fg["num"]), before=1, after=3)
    add_table(doc, ["序号", "类型", "标注说明"], [list(x) for x in fg["notes"]],
              widths=[1.1, 1.9, 13.6], center_cols={0, 1}, font_header=8.5, font_body=8.3)

# ============================ 3.5.4 提示文案 & 未实现项 ============================
doc.add_page_break()
heading2(doc, "3.5.4 关键状态与提示文案汇总")
para(doc, "下表汇总 7 幅原型中出现的关键状态标签与提示文案，便于验收时逐条核对「有没有提示、提示是否明确」。",
     10.5, False, DARK, "宋体", line=1.35, indent=True, space_after=4)
msg_rows = [
    ("登录", "失败", "账号或密码错误，请重新输入", "红色提示条（P-01 ⑥）"),
    ("登录", "失败", "验证码不正确", "红色提示条，并自动刷新验证码图片"),
    ("登录 / 注册", "成功", "注册成功，已自动登录，可以继续挂号了", "绿色成功提示条（flashMsg）"),
    ("科室 / 医生 / 排班", "提醒", "您当前未登录，可浏览科室、医生与排班余号；点击「去预约」时再登录或注册", "蓝色信息条（P-03 ③）"),
    ("排班页", "状态", "余号 N / 已约满（按钮置灰）/ 已停诊班次不展示", "绿色数字、灰色徽标（P-05 ④⑦⑧）"),
    ("确认挂号", "失败", "该号源刚被其他患者约走，请返回重新选择", "红色提示条（P-06 ⑨，并发冲突）"),
    ("确认挂号", "失败", "同一就诊人同一天同一时段只能预约 1 次", "红色提示条（重复预约校验）"),
    ("确认挂号", "成功", "挂号成功！预约单号 GH…，挂号费 ￥30.00 待支付，请在下方完成缴费", "绿色提示条并跳 P-09"),
    ("我的缴费", "提醒", "您有 N 笔费用待缴纳，请点击下方「去支付」完成缴费", "橙色提醒条（P-09 ①）；N=0 时隐藏"),
    ("支付确认", "失败", "请选择支付方式 / 无需重复支付 / 无权支付该账单", "红色提示条（P-10 ⑨ 服务端校验）"),
    ("支付确认", "成功", "支付成功！已通过「微信支付」支付 ￥30.00，发票号 FP…", "绿色提示条并返回 P-09"),
    ("列表页通用", "状态", "暂无账单记录 / 暂无预约记录 / 没有符合条件的记录", "表格空行占位（P-09 ⑨）"),
]
caption(doc, "表 3.5.10　关键状态与提示文案汇总", before=2, after=3)
add_table(doc, ["场景", "类型", "提示文案 / 状态文案", "展示形式与位置"], msg_rows,
          widths=[2.5, 1.2, 7.4, 5.5], center_cols={0, 1}, font_header=8.5, font_body=8.3)

heading2(doc, "3.5.5 未实现项（灰色色块）清单")
para(doc, "以下功能在原型中用灰色色块标出，属于本期明确不做的范围；其余白底元素均已对应到第 2 周起的编码计划。",
     10.5, False, DARK, "宋体", line=1.35, indent=True, space_after=4)
todo_rows = [
    ("P-01 登录页", "微信一键登录 / 短信验证码登录", "计划第 3 周（第三方登录需申请开放平台）"),
    ("P-03 科室选择页", "科室搜索 / 按拼音首字母索引", "后续迭代（第 3 周以后）"),
    ("P-05 排班与余号页", "按日期筛选 / 日历视图选号", "后续迭代"),
    ("P-06 确认挂号页", "电子健康卡 / 医保直接结算、挂号费减免", "本期不涉及（无医保接口）"),
    ("P-09 我的缴费页", "发票 PDF 下载 / 微信推送缴费提醒", "后续迭代"),
    ("P-10 支付确认页", "支付宝 / 微信真实扫码支付网关", "本期为模拟支付，不接真实 SDK"),
    ("P-17 后台统计看板", "实时数据推送（WebSocket）/ 按月对比分析", "后续迭代"),
]
caption(doc, "表 3.5.11　未实现项清单", before=2, after=3)
add_table(doc, ["所在图幅", "未实现内容", "说明 / 计划"], todo_rows,
          widths=[3.6, 6.6, 6.4], center_cols={0}, font_header=8.5, font_body=8.3)

para(doc, "编制：章钧　　　　审核：待指导教师核签　　　　日期：2026 年 12 月 17 日",
     9.5, False, DARK, "宋体", align=WD_ALIGN_PARAGRAPH.RIGHT, space_before=16)

doc.save(OUT)
print("saved:", OUT, "paragraphs:", len(doc.paragraphs), "tables:", len(doc.tables))

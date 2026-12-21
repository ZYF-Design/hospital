# -*- coding: utf-8 -*-
"""把 7 幅原型图 + 页面清单组装成《XX-医院门诊预约挂号系统-原型.docx》"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(BASE, "docs")
PROTO = os.path.join(DOCS, "proto")
OUT = os.path.join(DOCS, "XX-医院门诊预约挂号系统-原型.docx")

BLUE = RGBColor(0x1F, 0x4E, 0x79)
DARK = RGBColor(0x1F, 0x29, 0x37)
GRAY = RGBColor(0x6B, 0x72, 0x80)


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


def heading(doc, text, level=1):
    if level == 1:
        p = para(doc, text, 16, True, BLUE, "黑体", space_before=14, space_after=6)
    elif level == 2:
        p = para(doc, text, 12.5, True, BLUE, "黑体", space_before=10, space_after=4)
    else:
        p = para(doc, text, 11, True, DARK, "黑体", space_before=6, space_after=3)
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
    pf.line_spacing = 1.1
    if align is not None:
        p.alignment = align
    r = p.add_run(text)
    set_font(r, font, size, bold, color)


def add_table(doc, headers, rows, widths, size=9, header_bg="DCE6F1", center_cols=None):
    center_cols = center_cols or set()
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    tblPr = t._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tblPr.append(layout)
    for i, h in enumerate(headers):
        c = t.rows[0].cells[i]
        c.width = Cm(widths[i])
        shade(c, header_bg)
        set_cell_text(c, h, size, True, DARK, WD_ALIGN_PARAGRAPH.CENTER, "黑体")
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].width = Cm(widths[i])
            al = WD_ALIGN_PARAGRAPH.CENTER if i in center_cols else None
            set_cell_text(cells[i], str(v), size, False, DARK, al)
    # 列宽（Word 需要每个单元格都设）
    for r in t.rows:
        for i, c in enumerate(r.cells):
            c.width = Cm(widths[i])
    # 表头跨页重复 + 行不跨页断开
    trPr = t.rows[0]._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    for r in t.rows:
        r._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    return t


def caption(doc, text):
    p = para(doc, text, 10, True, DARK, "宋体", align=WD_ALIGN_PARAGRAPH.CENTER,
             space_before=4, space_after=4)
    p.paragraph_format.keep_with_next = True
    return p


def add_page_number_footer(section, prefix="医院门诊预约挂号系统 · 界面原型"):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(prefix + "　—　第 ")
    set_font(r, "宋体", 8.5, False, GRAY)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    p._p.append(fld)
    r2 = p.add_run(" 页")
    set_font(r2, "宋体", 8.5, False, GRAY)


# ========================================================================
doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.left_margin = Cm(2.2)
sec.right_margin = Cm(2.2)
sec.top_margin = Cm(2.2)
sec.bottom_margin = Cm(2.0)
add_page_number_footer(sec)

# 默认样式
st = doc.styles["Normal"]
st.font.name = "宋体"
st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

# ---------------- 封面 ----------------
for _ in range(4):
    para(doc, "", 10.5)
para(doc, "企业应用开发实训 · 第 1 周提交产物（W1-04）", 13, False, GRAY, "黑体",
     align=WD_ALIGN_PARAGRAPH.CENTER, space_after=18)
para(doc, "医院门诊预约挂号系统", 30, True, BLUE, "黑体",
     align=WD_ALIGN_PARAGRAPH.CENTER, space_after=10)
para(doc, "界 面 原 型 设 计", 22, True, DARK, "黑体",
     align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
para(doc, "（原型 PDF）", 12, False, GRAY, "宋体",
     align=WD_ALIGN_PARAGRAPH.CENTER, space_after=44)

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
    set_font(r1, "宋体", 13, True, DARK)
    r2 = p.add_run(v)
    set_font(r2, "宋体", 13, False, DARK)

for _ in range(4):
    para(doc, "", 10.5)
para(doc, "说明：本文件为低保真界面原型（线框图），不是系统运行截图；",
     10, False, GRAY, "宋体", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
para(doc, "灰色色块表示本期未实现的功能，页面编号与《页面清单》一一对应。",
     10, False, GRAY, "宋体", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)

doc.add_page_break()

# ---------------- 一、页面清单 ----------------
heading(doc, "一、页面清单")
para(doc, "系统按「患者端 / 医生端 / 后台管理端」三角色设计，共 17 个页面。其中患者端 10 个、医生端 2 个、"
          "后台管理端 5 个（含各角色共用的登录页）。页面编号 P-01～P-17 与第 3 章原型图题注一一对应；"
          "「对应功能编号」列指向第 2 章功能清单（患者 P-01～P-05、医生 D-01～D-04、管理员 A-01～A-06）。",
     10.5, False, DARK, "宋体", line=1.4, indent=True, space_after=6)

page_rows = [
    ("P-01", "登录页", "全部角色", "系统入口 / 访问内页被拦截时跳转", "账号、密码、图形验证码、登录按钮、立即注册链接、先看看科室链接、演示账号提示", "登录、刷新验证码、去注册、免登录浏览科室", "P-01 / D-01 / A-01"),
    ("P-02", "注册页", "患者", "P-01「立即注册」", "账号、密码、确认密码、真实姓名、手机号、身份证号、性别、注册按钮", "提交注册、返回登录（注册成功自动登录并回跳）", "P-01"),
    ("P-03", "科室选择页", "患者（免登录可看）", "系统默认首页 / 顶部「首页」", "顶部导航、未登录提示条、8 个一级科室卡片（名称、简介、查看医生按钮）", "进入医生列表、去登录/注册", "P-02"),
    ("P-04", "医生列表页", "患者（免登录可看）", "P-03 点「查看医生」", "科室名、医生卡片（头像、姓名、职称、擅长、挂号费、出诊状态）、查看排班按钮", "查看排班、返回科室", "P-02"),
    ("P-05", "排班与余号页", "患者（免登录可看）", "P-04 点「查看排班」", "医生信息卡、状态说明、未来 7 天排班行（日期、上午/下午、余号、去预约/已约满按钮）", "选择班次去预约、返回医生列表", "P-03"),
    ("P-06", "确认挂号页", "患者（需登录）", "P-05 点「去预约」", "挂号信息卡（医生、科室、日期、时段、号序、挂号费）、就诊人单选列表、添加就诊人链接、确认挂号/返回按钮、提示与错误条", "选择就诊人、提交挂号、去添加就诊人、返回重选", "P-03 / P-04"),
    ("P-07", "我的预约页", "患者", "顶部导航「我的预约」", "状态筛选（全部/已预约/已就诊/已完成/已取消）、预约卡片（单号、医生、日期时段、号序、状态、操作）、未缴提醒条、分页条", "筛选、取消预约、去缴费、查看病历处方", "P-03"),
    ("P-08", "就诊人管理页", "患者", "顶部导航「就诊人管理」", "就诊人表格（姓名、关系、性别、身份证脱敏、手机、操作）、新增/编辑就诊人表单", "新增、修改、删除就诊人", "P-04"),
    ("P-09", "我的缴费页", "患者", "顶部导航「我的缴费」；挂号/开方后自动跳转", "待缴提醒条、账单表格（单号、项目、就诊人、金额、状态、去支付按钮）、分页条", "去支付、翻页", "P-05"),
    ("P-10", "支付确认页", "患者", "P-09 点「去支付」", "账单明细、应付金额、支付方式卡片（支付宝/微信支付/现金）、确认支付/返回按钮、提示文案", "选择支付方式、确认支付、返回", "P-05"),
    ("P-11", "医生工作台", "医生", "医生登录后默认页", "日期筛选、状态筛选标签、候诊列表（号序、患者、时段、状态、接诊按钮）、分页条", "筛选、开始接诊", "D-01"),
    ("P-12", "接诊开方页", "医生", "P-11 点「接诊」", "患者信息、主诉、现病史、诊断、医嘱、处方明细行（药品名、规格、数量、单价、用法）、保存处方、结束就诊按钮", "填写病历、增删药品行、保存病历处方、结束就诊", "D-02 / D-03 / D-04"),
    ("P-13", "后台科室管理", "管理员", "后台「基础资料 / 科室管理」", "左侧折叠菜单、科室表格（编号、名称、上级、排序、状态、操作）、新增按钮、分页条", "新增、编辑、启停、删除", "A-02"),
    ("P-14", "后台医生管理", "管理员", "后台「基础资料 / 医生管理」", "医生表格（头像、姓名、科室、职称、挂号费、状态、操作）、新增/编辑表单（含头像上传）", "新增、编辑、上传头像、删除", "A-03"),
    ("P-15", "后台排班与号源", "管理员", "后台「业务管理 / 排班与号源」", "筛选（医生、日期）、排班表格（医生、科室、日期、时段、号源数、已约、状态、操作）、新增排班按钮、分页条", "新增排班、生成号源、停诊、查看号源明细", "A-04"),
    ("P-16", "后台收费管理", "管理员", "后台「业务管理 / 收费管理」", "缴费状态筛选、收费单表格（单号、患者、项目、金额、支付方式、缴费时间、发票号）、汇总条、分页条（只读，无收费按钮）", "筛选、查看", "A-05"),
    ("P-17", "后台统计看板", "管理员", "管理员登录后默认页 / 后台「统计分析 / 统计看板」", "指标卡（今日挂号、待就诊、累计接诊、爽约率）、近 7 天挂号量柱状图、科室分布环形图、医生工作量排行、导出 CSV 按钮", "切换时间范围、导出 CSV", "A-06"),
]
add_table(doc, ["页面编号", "页面名称", "所属角色", "入口", "主要元素", "主要操作", "对应功能编号"],
          page_rows, widths=[1.25, 1.75, 1.55, 2.35, 4.75, 3.15, 1.8], size=8,
          center_cols={0, 1, 2, 6})
para(doc, "注①：页面编号（P-01～P-17）与功能编号（P-01～P-05、D-01～D-04、A-01～A-06）是两套独立编号，"
          "二者通过上表最后一列关联；注②：带「免登录可看」的页面由 AuthFilter 白名单放行，"
          "涉及提交的 P-06、P-09、P-10 必须登录。", 8.5, False, GRAY, "宋体", space_before=4)

# ---------------- 二、标注约定 ----------------
heading(doc, "二、标注约定与图例")
para(doc, "每幅原型图右上角或元素旁带有橙色圆标（①～⑫），圆标序号对应图下方的「标注说明」表；"
          "图中所有字段、按钮、提示文案、分页方式与状态均在表中逐条说明。", 10.5, False, DARK, "宋体", line=1.4, indent=True)
legend_rows = [
    ("① 橙色圆标", "标注序号", "与每幅图后的「标注说明」表编号一一对应"),
    ("灰色块", "未实现 / 后续迭代", "如「微信一键登录」「发票 PDF 下载」「真实支付网关」，本期不实现，不冒充已完成"),
    ("绿色徽标 / 绿色文字", "正常状态", "如「有号」「已缴」「正常出诊」「余号 12」"),
    ("橙色徽标 / 文字", "待处理状态", "如「未缴」「待就诊」「挂号费」"),
    ("灰色徽标 / 置灰按钮", "不可用状态", "如「已约满」「已缴行的操作列为 —」"),
    ("红色提示条", "失败 / 错误提示", "如「账号或密码错误」「该号源刚被其他患者约走」"),
]
add_table(doc, ["图例", "含义", "说明"], legend_rows, widths=[4.2, 3.4, 9.0], size=9, center_cols={0, 1})
para(doc, "本原型共 7 幅图，覆盖登录页（表单）、科室选择页（列表）、排班与余号页（列表 + 状态）、"
          "确认挂号页（详情 + 表单）、我的缴费页（列表 + 分页 + 状态）、支付确认页（表单）、后台统计看板（后台管理页），"
          "满足「至少登录页、一个列表页、一个表单或详情页、一个后台管理页各一幅」的要求。",
     10.5, False, DARK, "宋体", line=1.4, indent=True, space_before=4)

# ---------------- 三、原型图 ----------------
doc.add_page_break()
heading(doc, "三、原型图（共 7 幅）")

figs = [
    dict(num="图 3.5.1", pid="P-01", name="登录页", img="P01_login.png",
         desc="患者、医生、管理员统一登录入口。校验顺序：前端非空与长度校验 → 后端验证码（一次性）→ 账号密码（加盐 MD5）→ 按角色分流；登录成功后更换 SessionId 防会话固定。",
         notes=[
             ("1", "字段", "账号输入框：必填，最多 20 位，登录失败时回显已输入的账号"),
             ("2", "字段", "密码输入框：必填，type=password，最多 20 位"),
             ("3", "字段", "验证码输入框：必填，4 位字符，不区分大小写，提交一次即失效（防重放）"),
             ("4", "按钮", "验证码图片：点击刷新（/auth/captcha?t=时间戳），看不清可点"),
             ("5", "按钮", "「登 录」提交按钮：POST /auth/doLogin；成功后患者→P-03，医生→P-11，管理员→P-17"),
             ("6", "提示文案", "错误提示条：「提示：账号或密码错误，请重新输入」；验证码错误提示「验证码不正确」并刷新图片"),
             ("7", "按钮", "「立即注册」链接：跳 P-02 并携带 redirect，注册成功自动登录回跳到原目标页"),
             ("8", "按钮", "「← 不登录，先看看科室」链接：进入 P-03 免登录浏览"),
             ("9", "未实现", "灰色块：微信一键登录 / 短信验证码登录（规划第 3 周，本期不做）"),
         ]),
    dict(num="图 3.5.2", pid="P-03", name="科室选择页", img="P03_depts.png",
         desc="系统默认首页（未登录也可访问）。一级科室以卡片网格展示，点击进入医生列表；未登录时只提示、不打断，只有点「去预约」才要求登录。",
         notes=[
             ("1", "状态", "顶部右侧未登录状态：「未登录 ｜ 登录 ｜ 注册」；登录后变为「姓名（患者）｜退出」"),
             ("2", "面包屑", "当前位置「首页 / 选择科室」"),
             ("3", "提示文案", "未登录提示条：「提示：您当前未登录，可浏览科室、医生与排班余号；点击『去预约』时再登录或注册」"),
             ("4", "字段", "页面标题「选择科室」+ 统计「共 8 个一级科室」"),
             ("5", "字段", "科室卡片（4 列 × 2 行）：科室名称 + 业务简介 + 顶部蓝色色条"),
             ("6", "按钮", "「查看医生 →」按钮：进入该科室（含下属二级科室）的医生列表 P-04"),
             ("7", "分页", "分页方式：8 个一级科室一次全部展示、不分页（按科室编号升序）"),
             ("8", "未实现", "灰色块：科室搜索 / 按拼音首字母索引（后续迭代）"),
         ]),
    dict(num="图 3.5.3", pid="P-05", name="排班与余号页", img="P05_schedule.png",
         desc="展示医生未来 7 天的排班与每个班次余号；余号来自号源表 t_slot 中 status=0 的个数。列表含「有号 / 已约满」两种状态，已约满按钮置灰不可点。",
         notes=[
             ("1", "字段", "医生姓名与职称：「赵一　主任医师」"),
             ("2", "字段", "科室徽标「呼吸内科」+ 挂号费「￥30.00」"),
             ("3", "状态", "出诊状态：「正常出诊」；停诊（schedule.status=0）的班次不展示"),
             ("4", "状态", "状态说明条：有号 → 余号 > 0 可点「去预约」；约满 → 余号 = 0 按钮置灰"),
             ("5", "字段", "排班日期与星期（含当天，未来 7 天）"),
             ("6", "字段", "时段徽标：「上午」/「下午」"),
             ("7", "字段", "余号数字：绿色显示剩余号数；为 0 时显示灰色「已约满」"),
             ("8", "按钮", "「去预约」主按钮 → P-06 确认挂号；「已约满」为禁用态（灰色、不可点击）"),
             ("9", "分页", "分页方式：未来 7 天排班一次全部展示（最多 14 条），不分页，按日期、时段升序"),
             ("10", "按钮", "「← 返回医生列表」链接 → P-04"),
             ("11", "未实现", "灰色块：按日期筛选 / 日历视图选号（后续迭代）"),
         ]),
    dict(num="图 3.5.4", pid="P-06", name="确认挂号页（表单 + 详情）", img="P06_confirm.png",
         desc="左侧为只读的挂号详情，右侧为就诊人选择表单。提交时后端依次校验「就诊人归属 → 同天同时段限约一次 → CAS 占号 → 唯一索引兜底」，任一步失败给出明确提示并回退。",
         notes=[
             ("1", "标题", "卡片标题「确认挂号信息」"),
             ("2", "详情字段", "医生：赵一 主任医师"),
             ("3", "详情字段", "就诊日期与时段：2026-12-19（周六）上午"),
             ("4", "详情字段", "号序与就诊时段「第 5 号（09:00-09:30）」+ 挂号费 ￥30.00"),
             ("5", "提示文案", "提示：「请核对挂号信息；提交成功后进入『我的缴费』完成支付；同一就诊人同一天同一时段只能预约 1 次」"),
             ("6", "表单区", "「选择就诊人」单选列表"),
             ("7", "字段", "就诊人选项：姓名（关系）+ 性别 + 身份证脱敏（前 3 后 4），默认选中「本人」"),
             ("8", "按钮", "「＋ 添加就诊人」链接 → P-08 就诊人管理页新增"),
             ("9", "提示文案", "失败提示条：「提示：该号源刚被其他患者约走，请返回重新选择」（并发占用，UPDATE 影响行数为 0）"),
             ("10", "按钮", "「确认挂号」主按钮：POST /patient/book，成功后跳 P-09 我的缴费"),
             ("11", "未实现", "灰色块：电子健康卡 / 医保直接结算、挂号费减免（后续迭代）"),
             ("12", "提示文案", "校验规则：未选择就诊人时确认按钮禁用并提示「请先选择就诊人」；提交后按钮防重复点击"),
         ]),
    dict(num="图 3.5.5", pid="P-09", name="我的缴费页（列表 + 分页 + 状态）", img="P09_bills.png",
         desc="患者查看当前账号下全部就诊人的挂号费 / 处方费账单，未缴排前；点「去支付」进入 P-10 选择支付方式。后台收费管理只读同步显示结果。",
         notes=[
             ("1", "提示文案", "待缴提醒条：「提示：您有 2 笔费用待缴纳，请点击下方『去支付』完成缴费（支持支付宝 / 微信 / 现金）。」无欠费时不显示"),
             ("2", "标题", "卡片标题「我的缴费」"),
             ("3", "字段", "列 1 收费单号：唯一编号（SF + 日期 + 序号），等宽显示"),
             ("4", "字段", "列 2 项目：「挂号费 / 处方费 · 科室 · 医生」；另有列 3 就诊人"),
             ("5", "字段", "列 4 金额：￥ + 两位小数，右对齐展示"),
             ("6", "状态", "列 5 状态标签：未缴（橙底橙字）/ 已缴（绿底绿字）"),
             ("7", "按钮", "列 6 操作：「去支付」→ P-10；已缴行显示「—」无操作"),
             ("8", "分页", "分页条：「共 23 条 · 每页 10 条 · 第 1 / 3 页」+ 上一页 / 页码 / 下一页"),
             ("9", "状态", "空状态：无账单时表格区显示「暂无账单记录」；已缴行只读"),
             ("10", "未实现", "灰色块：发票 PDF 下载 / 微信推送缴费提醒（后续迭代）"),
         ]),
    dict(num="图 3.5.6", pid="P-10", name="支付确认页（表单）", img="P10_pay.png",
         desc="支付方式由患者本人选择（支付宝 / 微信支付 / 现金到院窗口），服务端按白名单校验，且只允许支付当前账号下就诊人的未缴账单；支付成功后生成发票号并同步处方状态。",
         notes=[
             ("1", "标题", "卡片标题「支付确认」"),
             ("2", "详情字段", "账单明细：收费单号 / 收费项目 / 就诊人 / 缴费状态（未缴，橙色）"),
             ("3", "字段", "应付金额：大号橙色「￥30.00」，与账单金额一致（服务端再次核对）"),
             ("4", "表单区", "「选择支付方式（必选）」三分组卡片"),
             ("5", "字段", "支付方式 · 支付宝（选中态：蓝色粗边框 + 圆形勾选标记）"),
             ("6", "字段", "支付方式 · 微信支付"),
             ("7", "字段", "支付方式 · 现金（到院窗口）"),
             ("8", "提示文案", "提示：「支付成功后立即生成发票号并记为已缴；未缴费不影响当天就诊，但请在就诊前完成缴纳」"),
             ("9", "按钮", "「确认支付 ￥30.00」主按钮：POST /patient/doPay；校验支付方式白名单、账单归属、pay_status=0"),
             ("10", "按钮", "「返回我的缴费」次按钮 → P-09"),
             ("11", "未实现", "灰色块：支付宝 / 微信真实扫码支付网关（当前为模拟支付，未接入 SDK）"),
         ]),
    dict(num="图 3.5.7", pid="P-17", name="后台统计看板（后台管理页）", img="P17_stat.png",
         desc="管理员登录后的默认页。左侧为可折叠分组菜单，主区为指标卡 + 3 张图表 + 筛选与导出；数据来自 t_appointment 等表的实时聚合查询。",
         notes=[
             ("1", "导航", "左侧折叠菜单：业务管理（排班与号源、收费管理）/ 基础资料（科室管理、医生管理）/ 统计分析（统计看板），当前项蓝色高亮"),
             ("2", "标题", "顶栏页面标题「统计看板」"),
             ("3", "状态", "顶栏右侧：在线人数（Listener 统计）｜ 当前用户与角色 ｜ 退出"),
             ("4", "字段", "KPI 指标卡：今日挂号 / 待就诊 / 累计接诊 / 爽约率（含环比或说明小字）"),
             ("5", "图表", "近 7 天挂号量柱状图：横轴日期、纵轴条数，柱顶标数值"),
             ("6", "图表", "科室分布环形图：各科室挂号占比 + 中心总挂号数"),
             ("7", "图表", "医生工作量 Top 6 横向条形图：按接诊量降序"),
             ("8", "按钮", "时间范围切换：「近 7 天」（选中）/「近 30 天」"),
             ("9", "按钮", "「导出 CSV」：导出当前统计明细（UTF-8 带 BOM，Excel 可直接打开）"),
             ("10", "未实现", "灰色块：实时数据推送（WebSocket）/ 按月对比分析（后续迭代）"),
         ]),
]

for i, fg in enumerate(figs):
    if i > 0:
        doc.add_page_break()
    heading(doc, "3.5.%d　%s %s" % (i + 1, fg["pid"], fg["name"]), level=2)
    para(doc, fg["desc"], 9.5, False, GRAY, "宋体", line=1.3, space_after=4)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(os.path.join(PROTO, fg["img"]), width=Cm(16.2))
    caption(doc, "%s　%s %s" % (fg["num"], fg["pid"], fg["name"]))
    add_table(doc, ["序号", "类型", "标注说明"], fg["notes"],
              widths=[1.1, 1.9, 13.6], size=8.5, center_cols={0, 1})

# ---------------- 四、状态与提示文案汇总 ----------------
doc.add_page_break()
heading(doc, "四、关键状态与提示文案汇总")
para(doc, "下表汇总 7 幅原型中出现的状态标签与提示文案，便于验收时逐条核对「有没有提示、提示是否明确」。",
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
add_table(doc, ["场景", "类型", "提示文案 / 状态文案", "展示形式与位置"], msg_rows,
          widths=[2.4, 1.3, 7.4, 5.5], size=8.5, center_cols={0, 1})

# ---------------- 五、未实现项清单 ----------------
heading(doc, "五、未实现项（灰色色块）清单")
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
add_table(doc, ["所在图幅", "未实现内容", "说明 / 计划"], todo_rows,
          widths=[3.6, 6.6, 6.4], size=8.5, center_cols={0})

para(doc, "编制：章钧　　审核：严丹（指导教师）　　日期：2026 年 12 月 17 日",
     9, False, GRAY, "宋体", align=WD_ALIGN_PARAGRAPH.RIGHT, space_before=14)

doc.save(OUT)
print("saved:", OUT, "paragraphs:", len(doc.paragraphs), "tables:", len(doc.tables))

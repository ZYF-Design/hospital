# -*- coding: utf-8 -*-
"""按《企业应用开发实训项目文档模板（最终版）》填写医院门诊预约挂号系统项目文档。
保留模板封面、样式、节与页眉页脚；重建正文（前言/目录/5 章/结束语）。
"""
import os
import sys

import docx
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

HERE = os.path.dirname(os.path.abspath(__file__))
DOCS = os.path.dirname(HERE)
ROOT = os.path.dirname(DOCS)
FIGS = os.path.join(DOCS, "figs")
TEMPLATE = os.path.join(HERE, "template.docx")
OUT = os.path.join(DOCS, "企业应用开发实训项目文档-医院门诊预约挂号系统.docx")

sys.path.insert(0, os.path.join(ROOT, "tools"))
import build_db_section as BDS  # noqa: E402

from docx.enum.style import WD_STYLE_TYPE
doc = Document(TEMPLATE)
# 章标题「不进入目录」的副本样式（前言、目录自身不列入目录）
_st = doc.styles.add_style("章名不录", WD_STYLE_TYPE.PARAGRAPH)
_st.base_style = doc.styles["文档章名"]
body = doc.element.body
paras = doc.paragraphs
sectPr_final = body.find(qn("w:sectPr"))


# ============================ 模板封面与清理正文 ============================
def patch_cover():
    # p0 项目组号：最后一个 run 是带下划线的空白
    paras[0].runs[0].text = ""
    paras[0].runs[-1].text = " 第 16 组 "
    paras[14].runs[-1].text = "  医院门诊预约挂号系统  "
    paras[16].runs[-1].text = "  严丹  "
    paras[17].runs[-1].text = "  章钧、李昌奕、杨旺  "
    p26 = paras[26]
    p26.runs[0].text = "二○二六年十二月"
    for r in p26.runs[1:]:
        r.text = ""


def clear_body_after_cover():
    cover_p27 = paras[27]._p   # 封面节结束段落（含 sectPr）
    children = list(body)
    seen = False
    for el in children:
        if el is cover_p27:
            seen = True
            continue
        if not seen:
            continue
        if el is sectPr_final:
            continue
        body.remove(el)
    # 确保最终 sectPr 仍在 body 末尾
    if sectPr_final not in list(body):
        body.append(sectPr_final)
    elif body[-1] is not sectPr_final:
        body.remove(sectPr_final)
        body.append(sectPr_final)


patch_cover()
clear_body_after_cover()


# ============================ 基础排版辅助 ============================
def set_run_font(run, name="宋体", size=None, bold=None):
    run.font.name = name
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:eastAsia"), name)
    rFonts.set(qn("w:ascii"), "Times New Roman" if name == "宋体" else name)
    rFonts.set(qn("w:hAnsi"), "Times New Roman" if name == "宋体" else name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold


def P(text="", style="文档正文"):
    p = doc.add_paragraph(style=style)
    if text:
        set_run_font(p.add_run(text))
    return p


def P_bold(label, text, style="文档正文"):
    p = doc.add_paragraph(style=style)
    r1 = p.add_run(label)
    set_run_font(r1, size=None, bold=True)
    r2 = p.add_run(text)
    set_run_font(r2)
    return p


def chapter(text, newpage=True, in_toc=True):
    if newpage:
        doc.add_page_break()
    return doc.add_paragraph(text, style="文档章名" if in_toc else "章名不录")


def sec(text):
    return doc.add_paragraph(text, style="文档节名")


def h3(text):
    return doc.add_paragraph(text, style="文档一级标题")


def h4(text):
    return doc.add_paragraph(text, style="文档二级标题")


def caption(text):
    return doc.add_paragraph(text, style="文档标注")


def set_table_cell(cell, text, size=9, bold=False, align=WD_ALIGN_PARAGRAPH.CENTER, font="宋体"):
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(1)
    pf.space_after = Pt(1)
    pf.line_spacing = 1.0
    pf.left_indent = Cm(0)
    pf.right_indent = Cm(0)
    pf.first_line_indent = Cm(0)
    lines = str(text).split("\n")
    for i, ln in enumerate(lines):
        if i:
            p.add_run().add_break()
        r = p.add_run(ln)
        set_run_font(r, font, size, bold)


def _fixed_layout(tbl, widths):
    tbl.autofit = False
    tblPr = tbl._tbl.tblPr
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
    for i, w in enumerate(widths):
        tbl.columns[i].width = Cm(w)
        for cell in tbl.columns[i].cells:
            cell.width = Cm(w)


def add_table(headers, rows, widths, size=9, caption_text=None, header_size=None, first_col_left=False):
    if caption_text:
        caption(caption_text)
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _fixed_layout(tbl, widths)
    hs = header_size or size
    for j, h in enumerate(headers):
        set_table_cell(tbl.rows[0].cells[j], h, hs, True)
    # 表头跨页重复
    trPr = tbl.rows[0]._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    for i, row in enumerate(rows, 1):
        for j, val in enumerate(row):
            align = WD_ALIGN_PARAGRAPH.LEFT if (first_col_left and j == 0) else WD_ALIGN_PARAGRAPH.CENTER
            if j == len(row) - 1 and len(str(val)) > 12:
                align = WD_ALIGN_PARAGRAPH.LEFT
            set_table_cell(tbl.rows[i].cells[j], val, size, False, align)
    return tbl


def add_meta_table(meta_pairs, headers, rows, widths, size=9, caption_text=None):
    """测试计划类表格：前 4 行左侧标签 + 右侧合并单元格。"""
    if caption_text:
        caption(caption_text)
    ncol = len(headers)
    total = len(meta_pairs) + 1 + len(rows)
    tbl = doc.add_table(rows=total, cols=ncol)
    tbl.style = "Table Grid"
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _fixed_layout(tbl, widths)
    for ri, (label, val) in enumerate(meta_pairs):
        row = tbl.rows[ri]
        set_table_cell(row.cells[0], label, size, True)
        merged = row.cells[1]
        for k in range(2, ncol):
            merged = merged.merge(row.cells[k])
        set_table_cell(merged, val, size, False, WD_ALIGN_PARAGRAPH.LEFT)
    hr = tbl.rows[len(meta_pairs)]
    for j, h in enumerate(headers):
        set_table_cell(hr.cells[j], h, size, True)
    trPr = hr._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    for i, row in enumerate(rows, len(meta_pairs) + 1):
        for j, val in enumerate(row):
            align = WD_ALIGN_PARAGRAPH.LEFT if j <= 1 or j == ncol - 1 else WD_ALIGN_PARAGRAPH.CENTER
            set_table_cell(tbl.rows[i].cells[j], val, size, False, align)
    return tbl


def add_fig(filename, caption_text, width_cm=13.2):
    path = os.path.join(FIGS, filename)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_before = Pt(4)
    pf.space_after = Pt(2)
    pf.first_line_indent = Cm(0)
    pf.line_spacing = 1.0
    p.add_run().add_picture(path, width=Cm(width_cm))
    caption(caption_text)


def add_toc_field():
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run()
    fld_b = OxmlElement("w:fldChar")
    fld_b.set(qn("w:fldCharType"), "begin")
    fld_b.set(qn("w:dirty"), "true")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\h \\z \\t "文档章名,1,文档节名,2" '
    fld_s = OxmlElement("w:fldChar")
    fld_s.set(qn("w:fldCharType"), "separate")
    t = OxmlElement("w:t")
    t.text = "【目录将在打开文档时由 Word 自动更新】"
    fld_e = OxmlElement("w:fldChar")
    fld_e.set(qn("w:fldCharType"), "end")
    for el in (fld_b, instr, fld_s, t, fld_e):
        r._r.append(el)


# ============================ 前言 ============================
chapter("前  言", newpage=False, in_toc=False)
P_bold("1．项目开发目的", "")
P("随着医院门诊量持续增长，「排队久、挂号难、号源不透明」成为患者就诊的首要痛点：患者需要清晨到医院窗口排队，热门专家号常被黄牛或重复排队占据，"
  "医生与挂号员之间信息不同步，容易出现同一号源被重复预约、取消后退号不及时、处方与收费对不上账等问题。")
P("本项目的目的是开发一套面向患者、医生和挂号员（管理员）三角色的「医院门诊预约挂号系统」，实现从科室医生查询、排班放号、选号预约、"
  "医生接诊开方到患者自助缴费与统计分析的完整业务闭环，用数据库唯一索引与乐观锁从根本上解决号源超卖问题，让患者少跑腿、让门诊数据可追溯。")
P_bold("2．项目开发背景", "")
P("说明：")
P("A、软件系统名称：医院门诊预约挂号系统（Hospital Outpatient Appointment & Registration System）。")
P("B、任务提出者：湖南科技职业学院软件学院《企业应用开发实训》课程组（选题库 22 号·预约管理类）。")
P("C、本系统最终提供医院门诊使用：面向医院门诊患者（含家属代约）、门诊医生以及挂号员/系统管理员三类用户；以二级综合医院门诊场景为原型，"
  "覆盖呼吸内科、消化内科、心血管内科、神经内科、内分泌科、普外科、骨科、泌尿外科、儿科、皮肤科、五官科、口腔科、妇科等科室。")
P_bold("3．项目开发定义", "")
P("本系统包含以下功能模块：")
P("（1）用户与权限模块：患者注册登录（图形验证码、加盐 MD5 密码）、三类角色（PATIENT / DOCTOR / ADMIN）的登录与 URL 级权限拦截；")
P("（2）基础资料模块：科室二级树形管理、医生档案与头像管理（医生账号一对一绑定）；")
P("（3）排班与号源模块：按医生、日期、上午/下午排班，自动生成逐号号源（号序、状态、乐观锁版本号），支持停诊、恢复与删除；")
P("（4）预约挂号模块：患者按科室→医生→排班→号源逐级选择，选择就诊人后在同一事务内完成「CAS 占号 + 写预约单 + 生成挂号费账单」，支持我的预约与取消预约；")
P("（5）就诊人档案模块：一个账号可绑定本人、父母、子女等多位就诊人；")
P("（6）医生接诊模块：候诊列表、接诊（状态 BOOKED→VISITED）、书写病历、开处方（处方主表 + 明细从表，金额服务端计算）、结束就诊（VISITED→FINISHED）；")
P("（7）收费与缴费模块：挂号费与处方费统一生成收费单，患者端「我的缴费」自助选择支付宝/微信/现金支付并生成发票号，后台收费管理只读查看；")
P("（8）统计分析模块：挂号量趋势、预约状态分布、科室分布、医生工作量、号源使用率等看板及 CSV 导出。")
P_bold("4．项目开发平台", "")
P("开发语言：Java 17；Web 容器：Apache Tomcat 10.1（Jakarta EE 命名空间）；数据库：MySQL 8.0（InnoDB + utf8mb4）；"
  "后端技术：Servlet 6.0 + JSP/EL/JSTL 3.0 + 原生 JDBC（PreparedStatement）+ HikariCP 连接池 + Filter/Listener；"
  "前端技术：JSP 服务端渲染 + 原生 CSS/JavaScript；构建工具：Maven；开发工具：IntelliJ IDEA 2024.1、Navicat Premium、Windows 10/11。"
  "系统不使用 Spring、MyBatis 等框架，突出对 Servlet 生命周期、JDBC 事务、MVC 分层和数据库并发控制的掌握。")

# ============================ 目录 ============================
doc.add_page_break()
chapter("目  录", newpage=False, in_toc=False)
add_toc_field()

# ============================ 第1章 项目开发计划书 ============================
chapter("第1章 项目开发计划书")
sec("1.1项目范围")
P_bold("1、范围：", "本项目面向医院门诊预约挂号场景，范围包括患者端、医生端与后台管理端三个应用边界：")
P("（1）患者端（免登录可浏览）：科室列表、医生列表、排班与余号查询；注册登录后可预约挂号、查看/取消我的预约、管理就诊人档案、在我的缴费中自主缴费。")
P("（2）医生端：登录后进入当日候诊工作台，按状态查看预约患者，接诊、书写病历、开具处方并结束就诊。")
P("（3）后台管理端：科室管理（二级树形）、医生管理（账号绑定、头像上传）、排班与号源管理（新增/生成号源/停诊/删除）、收费管理（只读查看与统计）、统计看板与 CSV 导出。")
P("系统边界之外（不在本期实现）：真实支付宝/微信支付 SDK 对接、短信/微信通知、医保结算、药品库存与药房发药、电子病历归档与 CA 签名等。")
P_bold("2、项目代码：", "工程名 hospital-registration，Maven 结构（Servlet 6.0 + JSTL 3.0 + mysql-connector-j 8.3.0 + HikariCP 5.1.0 + JUnit 5）。"
  "源码位于 src/main/java/com/hnkj/hospital/ 下，共 7 个子包：entity（11 个实体）、dao（BaseDao + 11 个 DAO）、service（8 个业务类）、"
  "controller（BaseServlet + 8 个 Servlet）、filter（EncodingFilter、AuthFilter）、listener（AppContextListener、OnlineCountListener）、"
  "util（DBUtil、MD5Util、CaptchaUtil、CsvUtil、JsonUtil、ParamUtil、Page、BizException 等）；JSP/JSPF 共 33 个，位于 src/main/webapp/WEB-INF/views/ 与 common/；"
  "静态资源在 src/main/webapp/static/；数据库脚本为 16-医院门诊预约挂号系统-db.sql；单元测试位于 src/test/java，共 6 个测试类 20 条用例。")

sec("1.2客户资料")
P_bold("1、客户名：", "仁和医院（课程实训拟设客户，虚构名称）。")
P_bold("2、客户基本信息：", "二级综合医院，位于湖南省某市，现有职工约 600 人，开设内科（呼吸内科、消化内科、心血管内科、神经内科、内分泌科）、"
  "外科（普外科、骨科、泌尿外科）、儿科、皮肤科、五官科、口腔科、妇科等门诊科室，日均门诊量约 3000 人次。"
  "医院现有挂号方式以窗口排队为主，希望建设一套轻量、可维护的门诊预约挂号系统，先期覆盖线上预约、医生接诊开方、自助缴费与门诊统计，"
  "由信息科负责部署与日常维护（联系电话：0731-00000000，联系人：门诊部主任）。")

sec("1.3项目成果")
P("本项目最终形成的成果清单如下表所示：")
add_table(
    ["序号", "内容", "需求", "计划时间", "实际时间", "状态"],
    [
        ["1", "需求分析与系统设计：用例图、E-R 图、类图、时序图、界面原型", "完整描述三类角色全部功能", "12-14", "12-14", "已完成"],
        ["2", "数据库建库脚本 16-医院门诊预约挂号系统-db.sql（12 表、24 外键、每表≥5 条初始数据）", "执行一次即可建库并使用", "12-14", "12-15", "已完成"],
        ["3", "系统源码（52 个 Java 类、33 个 JSP/JSPF、app.css）与可部署 war 包", "按 MVC 分层，全量编译通过", "12-14", "12-15", "已完成"],
        ["4", "项目设计文档（含 E-R 图、12 张字段设计表、测试报告、操作手册）", "符合学院模板与验收清单", "12-14", "12-15", "已完成"],
        ["5", "单元测试（20 条）与集成测试报告、答辩 PPT", "测试全部通过，可现场演示", "12-15", "12-15", "已完成"],
    ],
    widths=[0.9, 4.5, 3.1, 1.4, 1.4, 1.5], size=9, caption_text="表1.3.1 项目成果清单")

sec("1.4资源需求")
P("项目开发、部署与验收所需资源如下表所示：")
add_table(
    ["序号", "资源", "作用", "占用时间", "当前可用状态", "获得途径"],
    [
        ["1", "JDK 17", "Java 编译与运行环境", "全程", "可用", "Oracle 官方下载安装"],
        ["2", "IntelliJ IDEA 2024.1", "代码开发、Maven 构建、Tomcat 调试", "全程", "可用", "学院机房/个人电脑已安装"],
        ["3", "Apache Tomcat 10.1", "Servlet 6.0 / JSP 运行容器", "全程", "可用（E:\\apache-tomcat10）", "Apache 官网下载"],
        ["4", "MySQL 8.0 + Navicat", "数据存储、建库与数据查询", "全程", "可用（MySQL80 服务运行中）", "MySQL 官网 + Navicat 客户端"],
        ["5", "Maven 本地仓库依赖", "servlet-api、JSTL 3.0、mysql-connector-j 8.3.0、HikariCP 5.1.0、slf4j 2.0、JUnit 5", "构建期", "可用", "Maven 中央仓库/本地 .m2"],
        ["6", "开发与演示电脑", "编码、部署、测试与答辩演示", "全程", "可用（Windows 10/11）", "个人电脑"],
    ],
    widths=[0.9, 3.0, 4.1, 1.3, 2.6, 2.5], size=9, caption_text="表1.4.1 资源需求")

sec("1.5分配任务")
P("项目小组共 3 人（章钧、李昌奕、杨旺），任务分配如下表所示：")
add_table(
    ["序号", "任务", "负责人"],
    [
        ["1", "需求分析、用例建模、数据库设计与建库脚本（12 张表、24 个外键、初始数据）", "章钧"],
        ["2", "后端核心实现：BaseServlet 分发、RegisterService 事务、SlotDao 乐观锁 CAS 扣号、AuthFilter 权限拦截", "章钧"],
        ["3", "前端 JSP 页面与交互：患者端科室/医生/排班/确认页、后台列表与表单、CSS 样式与常见乱码排查", "李昌奕"],
        ["4", "测试用例设计与执行：20 条单元测试、10 条集成测试、缺陷记录与回归验证", "杨旺"],
        ["5", "系统部署、答辩 PPT 制作与现场演示、文档统稿", "章钧、李昌奕、杨旺"],
    ],
    widths=[1.0, 10.6, 2.8], size=9, caption_text="表1.5.1 任务分配表")

# ============================ 第2章 系统需求规格说明书 ============================
chapter("第2章 系统需求规格说明书")
sec("2.1问题陈述")
P("医院现有门诊挂号采用窗口排队模式，存在以下问题：① 患者对号源分布不了解，热门科室与专家号在开窗后很短时间内被抢空，排队等待时间普遍超过 30 分钟；"
  "② 窗口手工登记容易发生同一号源重复预约、错约、漏约，取消后退号不及时造成号源浪费；③ 挂号员与医生之间靠纸质叫号单传递，接诊状态、病历与处方无法实时同步；"
  "④ 收费依靠窗口人工确认，支付方式、发票号与处方金额容易对不上账；⑤ 管理者无法实时掌握门诊量、科室分布与医生工作量，难以做排班决策。")
P("因此需要一套线上化、实时化、可追溯的门诊预约挂号系统，让患者提前看到科室医生与余号并完成预约缴费，让医生直接在系统中接诊开方，让管理者通过统计看板掌握门诊运行情况。")

sec("2.2要达到的目标")
P("（1）患者侧：未登录即可浏览科室、医生与排班；注册成功自动登录并回到原挂号页面；预约挂号一次成功，号源不超卖；可查看、取消预约并管理家人的就诊人档案；"
  "可在「我的缴费」自主选择支付宝/微信/现金完成挂号费与处方费支付。")
P("（2）医生侧：工作台按日期与状态展示候诊患者；接诊、病历、处方、结束就诊形成闭环；处方金额由服务端按「数量×单价」计算，无法被前端篡改。")
P("（3）管理侧：科室（二级树）、医生（含头像上传）、排班与号源可增删改查；收费管理只读展示患者缴费方式、时间与发票号；统计看板提供近 7 天挂号量、状态分布、科室分布、医生工作量、号源使用率及 CSV 导出。")
P("（4）技术目标：采用 JDBC 事务保证挂号/取消/接诊/保存处方的一致性；使用乐观锁 `version` + 唯一索引 `uk_appt_slot` 双重兜底防止超卖；"
  "所有 SQL 使用 PreparedStatement 防注入；密码加盐 MD5 存储；权限由 AuthFilter 统一拦截，越权返回 403；系统在 Tomcat 10.1 + MySQL 8.0 环境下可独立部署运行。")

sec("2.3具体的分析")
P("本系统角色分为患者、医生、挂号员/管理员三类。先给出总用例图，再按角色分别给出用例图、功能清单与每个用例的详细描述。")

# ---- 2.3.1 患者角色 ----
h3("2.3.1 患者角色")
P("1、患者角色用例图如下：")
add_fig("fig2-role_patient.png", "图2.3.1 患者角色用例图", 13.6)
P("2、患者需求功能清单：")
add_table(
    ["功能编号", "功能名称", "文中标题编号", "备注"],
    [
        ["P-01", "注册 / 登录", "2.3.1.1、2.3.1.2", "含图形验证码、加盐 MD5、注册自动登录"],
        ["P-02", "浏览科室与医生", "2.3.1.3", "未登录即可访问；一级科室连带显示子科室医生"],
        ["P-03", "预约挂号 / 取消预约", "2.3.1.4、2.3.1.5", "CAS 扣号 + 唯一索引兜底；同一就诊人同天同时段限约一次"],
        ["P-04", "就诊人管理", "2.3.1.6", "一个账号可绑定本人、父母、子女等多人"],
        ["P-05", "我的缴费", "2.3.1.7", "自助选择支付宝 / 微信 / 现金，生成发票号"],
    ],
    widths=[1.5, 2.6, 3.2, 7.1], size=9, caption_text="表2.3.1 患者需求功能清单", first_col_left=False)


def usecase_paras(num_title, func_desc, flow_desc, actor, pre, post):
    h4(num_title)
    P_bold("功能描述：", func_desc)
    P_bold("用例描述：", flow_desc)
    P_bold("参与者：", actor)
    P_bold("前置条件：", pre)
    P_bold("后置条件：", post)


usecase_paras(
    "2.3.1.1 登录",
    "校验患者输入的账号、密码和图形验证码，登录成功后进入患者端首页，并在会话中保存登录用户信息与角色。",
    "1）打开登录页，系统生成图形验证码（AWT 绘制，存入 Session 并设置 5 分钟过期）；2）输入账号、密码、验证码；3）提交 /auth/doLogin；"
    "4）服务端先用 MD5(明文 + \":\" + 用户名) 加盐校验密码，再比对验证码；5）校验通过写入 loginUser、记录登录日志，跳转到首页或拦截前的原地址。",
    "患者（t_user.role = PATIENT）。",
    "账号已注册且状态正常（status = 1）。",
    "Session 中写入 loginUser；登录日志表新增一条 SUCCESS 记录；页面跳转到科室列表。")
usecase_paras(
    "2.3.1.2 注册",
    "新患者创建登录账号，填写用户名、密码、确认密码、真实姓名、手机号、身份证号、性别，注册成功后自动登录并返回之前想去的页面。",
    "1）从登录页点「立即注册」，原页面地址通过 redirect 参数带入注册页；2）填写表单并提交 /auth/doRegister；3）服务端校验：用户名 3~16 位且不重复、"
    "密码不少于 6 位且两次一致、手机号 11 位、身份证 18 位；4）密码以 MD5(明文 + \":\" + 用户名) 写入 t_user（role=PATIENT），并自动创建一条「本人」就诊人档案；"
    "5）若带 redirect 参数则直接写入 Session 完成自动登录并跳回原页面，否则跳到登录页提示注册成功。",
    "未登录访客。",
    "用户名未被占用；表单格式合法。",
    "t_user 新增一条 PATIENT 账号记录；t_patient 新增一条「本人」就诊人；跳回原挂号/首页。")
usecase_paras(
    "2.3.1.3 浏览科室与医生",
    "展示一级/二级科室与医生列表，未登录也可浏览；点击一级科室时同时列出其下属二级科室的医生。",
    "1）访问 /patient/depts 查看科室卡片列表（显示每个科室的在岗医生数）；2）点击科室进入 /patient/doctors?deptId=xx；"
    "3）若为一级科室，BaseDataService.doctorsOfDept 会把子科室医生一并查出；4）选择医生进入 /patient/schedule 查看未来 7 天排班与余号。",
    "访客或患者。",
    "无（只读页面在 AuthFilter 白名单内，免登录可访问）。",
    "页面展示医生列表或排班余号；不修改数据库。")
usecase_paras(
    "2.3.1.4 预约挂号",
    "患者选择某位医生某天某时段的可用号源，选择一个就诊人后生成预约单，并同时生成挂号费账单。",
    "1）在排班页点击「去预约」进入确认页 /patient/confirm（未登录会被 AuthFilter 重定向到登录页并携带 redirect 参数）；2）核对医生、日期、时段、号序与挂号费，"
    "选择就诊人（或先到就诊人管理新增）；3）提交 /patient/book；4）RegisterService.book 开启事务：校验就诊人归属账号、校验该就诊人同天同时段是否已有有效预约、"
    "查号源状态；5）执行 CAS 扣号 `UPDATE t_slot SET status=1, version=version+1 WHERE id=? AND status=0 AND version=?`，影响行数为 0 表示号刚被抢；"
    "6）写入 t_appointment（唯一索引 uk_appt_slot 兜底）与挂号费 t_bill；7）提交事务后跳转「我的缴费」提示待支付。",
    "患者。",
    "已登录；就诊人属于当前账号；号源 status=0。",
    "t_slot 状态变为 1 且 version+1；t_appointment 新增一条 BOOKED 预约单；t_bill 新增一张 REG 未缴账单。")
usecase_paras(
    "2.3.1.5 取消预约与我的预约",
    "患者在「我的预约」按状态筛选查看预约单，对状态为 BOOKED 的预约单可以取消，系统退回号源并把挂号费账单置为已退。",
    "1）进入 /patient/appointments，按全部/已预约/已就诊/已完成/已取消/爽约筛选分页查看；2）对 BOOKED 单点「取消预约」；"
    "3）服务端在同一事务内：用 `WHERE id=? AND status='BOOKED'` 更新预约为 CANCELLED（影响行数 0 说明已被接诊或已取消），"
    "将号源退回 status=0 且 version+1，并把对应挂号费账单 pay_status 置为 2（已退）；4）刷新列表并提示取消成功。",
    "患者。",
    "已登录；预约单属于当前账号且状态为 BOOKED。",
    "t_appointment.status=CANCELLED、cancel_time 记录时间；t_slot 回到可用；t_bill.pay_status=2。")
usecase_paras(
    "2.3.1.6 就诊人管理",
    "维护账号下的实名就诊人档案，支持新增、编辑、删除，挂号和缴费都绑定到具体就诊人而不是账号本身。",
    "1）进入 /patient/patients 查看就诊人列表（身份证按前 3 后 4 脱敏显示）；2）点「新增就诊人」填写姓名、身份证、性别、出生日期、手机号、与本人关系；"
    "3）提交 /patient/addPatient，服务端校验身份证格式与当前账号下是否重复建档；出生日期为空时转 NULL 入库（避免 MySQL 严格模式下空串写入 DATE 报错）；"
    "4）老、幼等家人信息保存在同一账号下，挂号时在确认页选择对应就诊人。",
    "患者。",
    "已登录；身份证号 18 位合法；同一账号下未重复建档。",
    "t_patient 新增/更新/删除一条记录，仅影响当前账号下的档案。")
usecase_paras(
    "2.3.1.7 我的缴费",
    "患者查看当前账号下全部账单（未缴排前面），对未缴账单选择支付方式完成支付并生成发票号。",
    "1）进入 /patient/bills，顶部显示待缴笔数，列表展示收费单号、项目（挂号费/处方费）、就诊人、金额、状态；2）对未缴账单点「去支付」进入 /patient/pay 核对金额；"
    "3）选择支付方式：支付宝 / 微信支付 / 现金（到院窗口）；4）提交 /patient/doPay，服务端校验支付方式白名单、账单归属当前账号、pay_status=0；"
    "5）同一事务内更新账单为已缴、记录 pay_way 与 pay_time、生成发票号，若为处方费则同步把处方状态置为已缴费；6）返回「我的缴费」提示支付成功。",
    "患者。",
    "已登录；账单属于当前账号下的就诊人且 pay_status=0。",
    "t_bill.pay_status=1、pay_way/pay_time/invoice_no 写入；处方费对应 t_prescription.status=1；后台收费管理只读可见。")

# ---- 2.3.2 医生角色 ----
h3("2.3.2 医生角色")
P("1、医生角色用例图如下：")
add_fig("fig2-role_doctor.png", "图2.3.2 医生角色用例图", 13.6)
P("2、医生需求功能清单：")
add_table(
    ["功能编号", "功能名称", "文中标题编号", "备注"],
    [
        ["D-01", "医生登录与工作台", "2.3.2.1", "按日期与状态筛选候诊患者"],
        ["D-02", "接诊", "2.3.2.2", "BOOKED→VISITED，同时更新号源为已就诊"],
        ["D-03", "书写病历与开处方", "2.3.2.3", "处方主从表，金额由服务端计算并同步处方费账单"],
        ["D-04", "结束就诊", "2.3.2.4", "VISITED→FINISHED"],
    ],
    widths=[1.5, 2.6, 3.2, 7.1], size=9, caption_text="表2.3.2 医生需求功能清单")
usecase_paras(
    "2.3.2.1 医生登录与工作台",
    "医生使用工号账号登录后进入工作台，查看指定日期、指定状态的预约患者列表与待接诊人数。",
    "1）登录页输入医生账号（如 zhaoyi）与密码、验证码；2）登录成功后按角色进入 /doctor/workbench；3）工作台默认显示当日预约，可按日期与状态（BOOKED/VISITED/FINISHED/NO_SHOW 等）筛选；"
    "4）页面展示患者姓名、号序、时段、状态与操作按钮（接诊/查看病历）。",
    "医生（t_user.role = DOCTOR，且 t_doctor.user_id 关联）。",
    "医生账号启用且存在医生档案。",
    "进入医生工作台，展示候诊列表。")
usecase_paras(
    "2.3.2.2 接诊",
    "医生对状态为「已预约」的患者点击「接诊」，预约单进入「已就诊」，系统同时把对应号源标记为「已就诊」，并自动创建/加载病历。",
    "1）在工作台点击某患者的「接诊」；2）ClinicService.visit 校验该预约单属于当前医生且状态为 BOOKED；3）用 `UPDATE t_appointment SET status='VISITED', visit_time=NOW() WHERE id=? AND status='BOOKED'` "
    "推进状态（影响行数 0 说明患者已取消，抛出业务异常提示）；4）同步将号源置为已就诊（status=2）；5）若尚无病历则插入一条空病历，转发到接诊/病历页面。",
    "医生。",
    "预约单属于当前医生且 status=BOOKED。",
    "t_appointment.status=VISITED、visit_time 写入；t_slot.status=2；t_medical_record 存在一条记录。")
usecase_paras(
    "2.3.2.3 书写病历与开处方",
    "医生填写主诉、诊断、医嘱，并逐行录入处方药品（药名、规格、数量、单价、用法），系统计算金额并生成处方费账单。",
    "1）在接诊页填写主诉、诊断、医嘱；2）在处方明细区动态添加多行药品，输入药品名称、规格、数量、单价、用法用量；"
    "3）提交 /doctor/saveRecord，ClinicService.saveRecord 在同一事务内：更新病历、按「先删后插」保存处方主表与明细（金额 = Σ 数量×单价，服务端计算）、"
    "生成或同步处方费账单金额；4）返回病历页提示「病历已保存，处方金额 xx 元」。",
    "医生。",
    "预约单属于当前医生且已处于 VISITED 状态；处方至少包含一行合法明细。",
    "t_medical_record 更新；t_prescription 与 t_prescription_item 保存；t_bill 新增/更新一条 PRESCRIPTION 类型的未缴账单。")
usecase_paras(
    "2.3.2.4 结束就诊",
    "医生完成诊疗后点击「结束就诊」，预约单由 VISITED 变为 FINISHED，流程结束。",
    "1）在病历页点击「结束就诊」；2）服务端执行 `UPDATE t_appointment SET status='FINISHED' WHERE id=? AND status='VISITED'`；"
    "3）返回工作台并提示「就诊已完成」。",
    "医生。",
    "预约单属于当前医生且 status=VISITED。",
    "t_appointment.status=FINISHED；统计看板中该医生工作量与完成数同步变化。")

# ---- 2.3.3 管理员角色 ----
h3("2.3.3 管理员角色")
P("1、管理员（挂号员）用例图如下：")
add_fig("fig2-role_admin.png", "图2.3.3 管理员角色用例图", 13.6)
P("2、管理员需求功能清单：")
add_table(
    ["功能编号", "功能名称", "文中标题编号", "备注"],
    [
        ["A-01", "管理员登录", "2.3.3.1", "role=ADMIN，进入后台首页"],
        ["A-02", "科室管理", "2.3.3.2", "二级树形，科室下有医生/排班时禁止删除"],
        ["A-03", "医生管理", "2.3.3.3", "账号一对一绑定，头像 jpg/png ≤2MB"],
        ["A-04", "排班与号源", "2.3.3.4", "唯一索引防重复排班；生成号源幂等；停诊/删除校验已约数"],
        ["A-05", "收费管理", "2.3.3.5", "只读查看支付方式、时间、发票号与汇总"],
        ["A-06", "统计看板与导出", "2.3.3.6", "指标卡 + 3 张图表 + CSV 导出"],
    ],
    widths=[1.5, 2.6, 3.2, 7.1], size=9, caption_text="表2.3.3 管理员需求功能清单")
usecase_paras(
    "2.3.3.1 管理员登录",
    "管理员（挂号员）使用后台账号登录，成功后进入后台统计看板，可访问 /admin/* 下全部管理功能。",
    "1）使用账号 admin 登录；2）系统校验角色为 ADMIN；3）AuthFilter 对 /admin/* 校验登录状态与角色，非管理员访问返回 403；4）进入统计看板。",
    "管理员（t_user.role = ADMIN）。",
    "账号启用。",
    "进入后台首页，Session 中 loginUser.role=ADMIN；登录日志写入。")
usecase_paras(
    "2.3.3.2 科室管理",
    "以二级树形结构展示科室，支持新增、编辑、删除一级/二级科室，并维护名称、编码、位置、简介、排序号与启用状态。",
    "1）进入 /admin/dept/list 查看科室树（一级科室下缩进展示二级科室）；2）新增/编辑保存 /admin/dept/save，校验科室编码唯一；"
    "3）删除前校验：存在子科室、科室下存在医生、科室存在排班记录时不允许删除并给出提示；否则删除。",
    "管理员。",
    "已登录且角色为 ADMIN。",
    "t_department 新增/更新/删除；科室树与患者端科室列表同步更新。")
usecase_paras(
    "2.3.3.3 医生管理",
    "维护医生档案：绑定医生登录账号、选择所属科室、填写姓名/职称/擅长/简介/挂号费，上传医生头像。",
    "1）进入 /admin/doctor/list 按科室、关键字、出诊状态筛选分页查看；2）新增/编辑医生：选择未绑定的医生账号、所属科室，填写信息并上传头像（jpg/png，≤2MB，保存到 uploads/ 目录）；"
    "3）保存时校验 user_id 一对一唯一（uk_doctor_user）；4）医生存在排班记录时禁止删除，只可停诊。",
    "管理员。",
    "已登录；医生账号角色为 DOCTOR 且未被其他医生档案绑定。",
    "t_doctor 新增/更新；头像文件保存在 webapp/uploads/ 下；患者端医生列表同步。")
usecase_paras(
    "2.3.3.4 排班与号源管理",
    "为医生安排某天上午/下午的出诊班次，设置号源总数与挂号费，自动生成逐号号源；支持生成号源、停诊/恢复、号源明细查看与删除空排班。",
    "1）进入 /admin/schedule/list 按医生与日期查看排班列表（含已生成号源数、已约数）；2）新增排班：选择医生、日期、上午/下午、号源数，"
    "唯一索引 uk_sched(doctor_id, work_date, period) 防止重复排班；3）保存后生成 1..max_num 条号源（uk_slot 防止重复号序）；"
    "4）停诊把班次置为停诊并收回可用号源；删除班次前校验已约数，已有患者预约时只能停诊不能删除。",
    "管理员。",
    "已登录；医生存在且出诊中。",
    "t_schedule 新增/更新/删除；t_slot 批量生成/状态更新；患者端排班余号同步。")
usecase_paras(
    "2.3.3.5 收费管理（只读）",
    "查看全部收费单（挂号费与处方费），按缴费状态筛选；缴费由患者在「我的缴费」自助完成，后台只展示支付方式、缴费时间、发票号与金额汇总。",
    "1）进入 /admin/bill/list，可按 payStatus 筛选未缴/已缴/已退；2）列表展示收费单号、项目、就诊人、科室/医生、金额、缴费方式、缴费时间、发票号；"
    "3）页面上方展示笔数与金额汇总，页面不含收费按钮（防止窗口重复收费）。",
    "管理员。",
    "已登录。",
    "只读查询 t_bill 与关联表，不修改数据。")
usecase_paras(
    "2.3.3.6 统计看板与导出",
    "展示当日及近 7 天挂号量、预约状态分布、科室分布、医生工作量、号源使用率等指标与图表，并支持导出 CSV。",
    "1）进入 /admin/stat/index 查看 5 个指标卡与 3 张图表；2）StatService 分别执行聚合 SQL：按日期分组统计近 7 天挂号量、按状态分组统计占比、"
    "按科室/医生分组统计工作量、按号源总数与已用数计算使用率；3）点击导出调用 CsvUtil 生成 UTF-8 BOM 的 CSV 文件下载，字段含逗号、引号、换行时按 CSV 规范转义。",
    "管理员。",
    "已登录。",
    "无（只读查询并下载文件）。")

# ============================ 第3章 系统设计书 ============================
chapter("第3章 系统设计书")
sec("3.1组织结构图")
P("系统采用 B/S 结构，按使用角色划分为患者端、医生端与后台管理端三个应用入口，均通过 AuthFilter 按 URL 前缀（/patient/*、/doctor/*、/admin/*）进行登录与角色校验。")
P("患者端功能结构如下图所示，覆盖从注册登录、查询号源、预约挂号到取消预约、管理就诊人、自助缴费的完整流程。")
add_fig("fig3-struct_patient.png", "图3.1.1 患者端功能结构图", 13.8)
P("医生端聚焦「候诊—接诊—病历处方—结束就诊」闭环；后台管理端面向挂号员/管理员，负责科室、医生、排班号源、收费查看与统计分析，具体功能结构如下图 3.1.2 所示。")
add_fig("fig3-struct_admin.png", "图3.1.2 医生端与后台管理端功能结构图", 13.8)

sec("3.2数据库设计")
h3("3.2.1 数据库")
P_bold("数据库名称：", "hospital_registration")
P_bold("中文名称或意义：", "医院门诊预约挂号系统数据库")
P_bold("创建日期：", "2026.12.14")
P_bold("创建人：", "章钧")
P("数据库采用 MySQL 8.0、InnoDB 引擎、utf8mb4 字符集，共 12 张表、24 个外键约束、9 个唯一索引、13 个普通索引；每张表统一包含 create_time 与 update_time（update_time 带 ON UPDATE CURRENT_TIMESTAMP 自动刷新）。"
  "建库脚本命名为 16-医院门诊预约挂号系统-db.sql，执行后每张表至少有 5 条初始数据，末尾逐表打印行数便于核对。数据库 E-R 图如图 3.2.1 所示。")
add_fig("fig3-2_er.png", "图3.2.1 数据库 E-R 图", 12.8)

h3("3.2.2 表设计")
P("本数据库总共包含 12 个数据表，具体如下表所示：")
add_table(
    ["表名", "存储实体描述", "类型", "全文索引键", "主键", "引用字段"],
    [
        ["t_user", "用户表（患者/医生/管理员账号）", "基础表", "（无）", "id", "—"],
        ["t_department", "科室表（一、二级科室树形）", "基础表", "（无）", "id", "parent_id 逻辑引用 t_department.id"],
        ["t_doctor", "医生表（医生档案与账号、科室绑定）", "基础表", "（无）", "id", "user_id→t_user.id；dept_id→t_department.id"],
        ["t_schedule", "医生排班表（医生+日期+时段）", "业务表", "（无）", "id", "doctor_id→t_doctor.id；dept_id→t_department.id"],
        ["t_slot", "号源表（逐号记录，版本号乐观锁）", "业务表", "（无）", "id", "schedule_id→t_schedule.id；doctor_id→t_doctor.id；dept_id→t_department.id"],
        ["t_patient", "就诊人表（实名档案，与账号一对多）", "基础表", "（无）", "id", "user_id→t_user.id"],
        ["t_appointment", "预约挂号单表（业务主表）", "业务表", "（无）", "id", "user_id→t_user.id；patient_id→t_patient.id；doctor_id→t_doctor.id；dept_id→t_department.id；slot_id→t_slot.id"],
        ["t_medical_record", "接诊记录表（病历，与预约单 1:1）", "业务表", "（无）", "id", "appointment_id→t_appointment.id；patient_id→t_patient.id；doctor_id→t_doctor.id"],
        ["t_prescription", "处方主表（一次就诊一张处方）", "业务表", "（无）", "id", "record_id→t_medical_record.id；appointment_id→t_appointment.id；patient_id→t_patient.id；doctor_id→t_doctor.id"],
        ["t_prescription_item", "处方明细表（一行一种药品）", "业务表", "（无）", "id", "prescription_id→t_prescription.id"],
        ["t_bill", "收费单表（挂号费与处方费统一收费）", "业务表", "（无）", "id", "appointment_id→t_appointment.id；patient_id→t_patient.id"],
        ["t_login_log", "登录日志表（成功/失败留痕）", "日志表", "（无）", "id", "user_id→t_user.id"],
    ],
    widths=[2.1, 2.9, 1.1, 1.2, 1.0, 6.1], size=8, caption_text="表3.2.1 数据库表", header_size=8.5)

DESC = {
    "t_user": "用户基本信息表，存储患者、医生、管理员三类账号；密码采用 MD5(明文 + \":\" + 用户名) 加盐存储。",
    "t_department": "科室信息表，通过 parent_id 逻辑自关联形成「一级科室—二级科室」树形结构（根科室 parent_id=0）。",
    "t_doctor": "医生档案表，通过 user_id 与登录账号一对一绑定，通过 dept_id 归属科室，保存职称、擅长、简介、挂号费与头像。",
    "t_schedule": "医生排班表，一位医生一天分上午/下午两个班次；唯一索引 uk_sched(doctor_id, work_date, period) 防止重复排班。",
    "t_slot": "号源表，一个排班生成 N 条逐号记录；status 表示可用/已预约/已就诊/停诊，version 为乐观锁版本号用于 CAS 扣号。",
    "t_patient": "就诊人（实名档案）表，一个账号可绑定本人、父母、子女等多位就诊人；预约单、病历、处方、收费单均关联到具体就诊人。",
    "t_appointment": "预约挂号单表（业务主表），记录下单账号、就诊人、医生、科室、号源、日期时段号序快照、挂号费与状态；唯一索引 uk_appt_slot 保证一个号源只能被一张预约单占用。",
    "t_medical_record": "接诊记录（病历）表，一个预约单对应一条记录（uk_record_appt 唯一），记录主诉、诊断与医嘱。",
    "t_prescription": "处方主表，记录对应病历、预约单、就诊人、开方医生、处方总金额与缴费状态（0 未缴费 / 1 已缴费）。",
    "t_prescription_item": "处方明细表（主从表），一行一种药品，记录药名、规格、数量、单价、金额与用法用量；随处方主表级联删除。",
    "t_bill": "收费单表，挂号费（REG）与处方费（PRESCRIPTION）统一落表，记录金额、缴费状态、支付方式（支付宝/微信/现金）、缴费时间与发票号。",
    "t_login_log": "登录日志表，记录登录账号、IP、结果（SUCCESS/FAIL）与登录时间，供安全审计使用。",
}
MODULES = {
    "t_user": "登录注册模块、权限控制模块、医生管理模块。",
    "t_department": "科室管理模块、患者浏览科室模块、医生管理模块。",
    "t_doctor": "医生管理模块、患者选择医生模块、排班管理模块。",
    "t_schedule": "排班与号源管理模块、患者查询排班模块。",
    "t_slot": "排班生成号源模块、预约挂号模块、取消预约模块。",
    "t_patient": "就诊人管理模块、预约挂号模块。",
    "t_appointment": "预约挂号模块、我的预约模块、医生工作台模块、统计看板模块。",
    "t_medical_record": "医生接诊与病历模块。",
    "t_prescription": "医生开处方模块、患者缴费模块。",
    "t_prescription_item": "医生开处方模块。",
    "t_bill": "患者自助缴费模块、后台收费管理模块、统计看板模块。",
    "t_login_log": "登录注册模块（登录日志）。",
}


def input_range(typ, desc):
    t = typ.upper()
    if t == "DECIMAL":
        return "数字（金额）"
    if t == "INT":
        return "整数"
    if t == "TINYINT":
        return "整数（枚举）"
    if t == "DATE":
        return "日期"
    if t == "DATETIME":
        return "日期时间"
    if t == "CHAR":
        return "定长字符"
    return "字符/数字"


for idx, t in enumerate(BDS.TABLES, 1):
    name = t["name"]
    P("%d、%s（%s）" % (idx, name, t["cn"].split("（")[0]))
    P(DESC[name])
    P("使用模块：" + MODULES[name])
    P("表结构说明如下：")
    rows = []
    for field, typ, length, null, default, key, index, desc in t["fields"]:
        rows.append([
            field,
            desc,
            typ,
            length if length not in ("—", "") else "—",
            input_range(typ, desc),
            null,
            default,
        ])
    add_table(
        ["字段名", "中文描述", "数据类型", "长度", "输入范围", "是否允许为空", "默认值"],
        rows,
        widths=[2.4, 2.9, 1.7, 0.9, 2.0, 1.3, 2.8],
        size=7.5,
        caption_text="表3.2.%d %s表" % (idx + 1, name),
        header_size=8,
    )

sec("3.3类图")
h3("3.3.1 包图")
P("系统后端按职责划分为 7 个 Java 包：com.hnkj.hospital.entity（实体）、dao（数据访问）、service（业务逻辑）、controller（控制器）、filter（过滤器）、listener（监听器）与 util（工具类），包结构及调用关系如下图所示。")
add_table(
    ["包名", "主要功能"],
    [
        ["com.hnkj.hospital.entity", "11 个实体类（User、Department、Doctor、Schedule、Slot、Patient、Appointment、MedicalRecord、Prescription、PrescriptionItem、Bill），与数据库表一一对应，仅含属性与 getter/setter。"],
        ["com.hnkj.hospital.dao", "BaseDao 统一 JDBC 模板与预编译参数绑定；11 个表 DAO 负责单表 SQL、条件查询与事务内更新（不提交事务）。"],
        ["com.hnkj.hospital.service", "8 个业务类：UserService、BaseDataService、ScheduleService、RegisterService、ClinicService、PatientService、BillService、StatService；事务边界全部在 Service。"],
        ["com.hnkj.hospital.controller", "BaseServlet 统一分发 action；8 个 Servlet（Auth、Patient、Doctor、Dept、DoctorAdmin、Schedule、Bill、Stat）负责参数解析、调用 Service、转发/重定向。"],
        ["com.hnkj.hospital.filter", "EncodingFilter 统一 UTF-8 编码；AuthFilter 登录状态、角色权限与白名单拦截。"],
        ["com.hnkj.hospital.listener", "AppContextListener 启动初始化 HikariCP 连接池并释放资源；OnlineCountListener 统计已登录在线人数。"],
        ["com.hnkj.hospital.util", "DBUtil、MD5Util、CaptchaUtil、CsvUtil、JsonUtil、ParamUtil、Page、BizException 等公共工具与分页、异常类型。"],
    ],
    widths=[4.0, 10.4], size=8.5, caption_text="表3.3.1 包说明表", first_col_left=True)
add_fig("fig3-package.png", "图3.3.1 系统包图", 13.8)

h3("3.3.2 com包")
P("com.hnkj.hospital 包中的核心类关系如下图所示（实体类位于 entity 包，Service 依赖 DAO，DAO 依赖实体与 DBUtil；省略 getter/setter 与工具类）。")
add_fig("fig3-3_class.png", "图3.3.2 com包中的类关系图", 14.0)
P("各主要类的职责说明如下表所示：")
add_table(
    ["类名", "主要功能"],
    [
        ["BaseDao", "封装 queryList/queryOne/update/insertReturnKey 等 JDBC 模板，全部使用 PreparedStatement 预编译；提供带 Connection 的重载供事务使用。"],
        ["UserDao / LoginLogDao", "按用户名/角色查询账号、新增注册用户、更新状态与密码；写入与查询登录日志。"],
        ["DepartmentDao / DoctorDao", "科室树查询、子科室与医生数统计、科室/医生增删改；按科室集合查询出诊医生。"],
        ["ScheduleDao / SlotDao", "排班 CRUD 与唯一性校验；号源批量生成、按医生日期时段查可用号、CAS 占号（takeSlot）、退回号源、号源明细。"],
        ["PatientDao", "就诊人按账号查询、新增、编辑、删除与重复建档校验。"],
        ["AppointmentDao", "预约单新增、我的预约分页筛选、条件状态迁移（markVisited/cancel/finish/markNoShow）及今日候诊查询。"],
        ["MedicalRecordDao / PrescriptionDao", "病历按预约单查询/新增/更新；处方主从表的保存、删除明细后重插、金额更新与缴费状态同步。"],
        ["BillDao", "收费单新增、分页/归属查询、按缴费状态统计、更新金额及患者支付（pay_status=0 条件更新）。"],
        ["UserService", "注册/登录校验（用户名、密码强度、手机号、身份证、加盐 MD5）、用户禁用启用与分页查询。"],
        ["BaseDataService", "科室与医生业务：科室树构建、删除科室前引用校验（子科室/医生/排班）、一级科室连带子科室医生查询。"],
        ["ScheduleService", "排班新增（防重复）、号源生成、停诊/恢复、删除班次（校验已预约数）、患者端未来 7 天排班与余号。"],
        ["RegisterService", "挂号核心事务：校验就诊人归属、同天同时段重复预约校验、CAS 扣号、写预约单、生成挂号费账单、取消预约并退回号源。"],
        ["ClinicService", "接诊状态推进、病历读写、处方主从表保存与金额计算、同步处方费账单、结束就诊。"],
        ["BillService / StatService", "患者自助缴费（支付方式白名单、账单归属、防重复支付、同步处方状态）与统计看板聚合查询。"],
        ["AuthFilter / EncodingFilter", "Filter：白名单放行（科室/医生/排班只读页）、未登录重定向并记录来源地址、角色越权返回 403；统一请求响应 UTF-8 编码。"],
        ["AppContextListener / OnlineCountListener", "Listener：应用启动时初始化 HikariCP 连接池并保存到 ServletContext；Session 登录用户属性变化时原子统计在线人数。"],
        ["DBUtil / MD5Util / CaptchaUtil", "工具：获取/归还连接池连接，事务关闭并恢复自动提交；加盐 MD5；AWT 绘制图形验证码。"],
        ["CsvUtil / JsonUtil / Page / ParamUtil", "工具：CSV 转义导出（UTF-8 BOM）；JSON 响应拼接；分页对象；请求参数安全取值与类型转换。"],
    ],
    widths=[4.4, 10.0], size=8.5, caption_text="表3.3.2 com包中的类", first_col_left=True)

h3("3.3.3 web 视图层（JSP 页面与前端资源）")
P("本系统前端采用服务端渲染的 JSP 视图，不单独划分 Java client 类包；页面按角色组织在 WEB-INF/views 下，公共头部、导航与分页抽取为 jspf 片段，核心页面与资源清单如下表所示。")
add_table(
    ["目录 / 文件", "主要功能"],
    [
        ["WEB-INF/views/auth/login.jsp、register.jsp", "登录页（账号、密码、验证码、注册入口）与患者注册页（redirect 回原页面）。"],
        ["WEB-INF/views/patient/depts.jsp、doctors.jsp、schedule.jsp", "患者端免登录浏览：科室卡片、医生列表、排班与余号（余号为 0 置灰）。"],
        ["WEB-INF/views/patient/confirm.jsp、appointments.jsp", "确认挂号页（选择就诊人）与我的预约（状态筛选、取消预约、待缴提示）。"],
        ["WEB-INF/views/patient/patients.jsp、bills.jsp、pay.jsp", "就诊人管理；我的缴费列表；支付确认页（支付宝/微信/现金三选一）。"],
        ["WEB-INF/views/doctor/workbench.jsp、visit.jsp", "医生工作台（候诊列表）与接诊/病历/处方录入页（动态明细行与金额合计）。"],
        ["WEB-INF/views/admin/*.jsp", "后台：统计看板、科室列表/编辑、医生列表/编辑（头像）、排班列表/编辑、号源明细、收费列表（只读）。"],
        ["WEB-INF/views/common/*.jspf", "head/admin_head/patient_nav/patient_foot/pager/taglib 公共片段：样式引入、导航、在线人数、退出、分页条。"],
        ["static/css/app.css", "全站统一样式（卡片、表格、表单、按钮、侧边栏折叠菜单、支付方式卡片等），所有页面共用。"],
        ["WEB-INF/web.xml", "Servlet 6.0 配置：编码、错误页（403/404/500/BizException）、全局 JSP 编码 page-encoding=UTF-8（含 jspf）。"],
    ],
    widths=[5.4, 9.0], size=8.5, caption_text="表3.3.3 webapp 视图与前端资源清单", first_col_left=True)

sec("3.4时序图")
P("本节给出两条核心业务链路的时序图（其余用例流程见第 2 章用例描述）。")
h3("3.4.1 预约挂号（含乐观锁扣号）")
P("患者预约挂号时，请求由 PatientServlet 接收并交给 RegisterService 处理；RegisterService 在同一事务内先校验就诊人归属与重复预约，再通过 SlotDao.takeSlot 执行乐观锁 CAS 扣号，"
  "由 AppointmentDao 写入预约单（uk_appt_slot 唯一索引兜底）并由 BillDao 生成挂号费账单，全部成功才提交事务。")
add_fig("fig3-4_seq_book.png", "图3.4.1 预约挂号时序图", 13.8)
P("关键点：占号与写单必须在同一事务内。若先写单再占号，占号失败时会留下指向被占号源的脏单；若先占号后写单失败必须回滚占号，否则号源被锁死无人可用。"
  "并发时只有一条线程的 takeSlot 影响行数为 1，其余线程得到 0 并收到「手慢了，这个号刚被别人约走」的业务提示。")

h3("3.4.2 接诊与开处方")
P("医生接诊时，ClinicService 先以条件更新（WHERE status='BOOKED'）把预约单推进为 VISITED 并同步号源为已就诊，随后写入/加载病历；"
  "保存处方时在同一事务内更新病历、保存处方主从表（主表 + 明细）、同步处方费账单金额，任何一步失败整体回滚。")
add_fig("fig3-5_seq_visit.png", "图3.4.2 接诊与开处方时序图", 13.8)
P("关键点：状态迁移一律带原状态条件（如 `WHERE id=? AND status='BOOKED'`），确保患者取消预约与医生接诊并发时不会出现「已取消又被接诊」；"
  "处方金额由服务端按 Σ 数量×单价 计算，禁止信任前端传入的合计金额。")

sec("3.5界面原型设计")
P("系统界面采用轻量卡片式布局与统一蓝色主题。本节按《第1周任务与提交产物清单》模板 D 给出页面清单与 7 幅低保真原型图；原型图使用绘图工具绘制（线框图，非系统运行截图），"
  "每幅图用橙色圆标标注字段、按钮、提示文案、分页方式与状态，灰色色块表示本期未实现的功能，图幅编号与页面清单中的页面编号一一对应。")

h3("3.5.1 页面清单")
P("系统按患者端、医生端、后台管理端三类角色共设计 17 个页面：患者端 10 个（P-01～P-10）、医生端 2 个（P-11～P-12）、后台管理端 5 个（P-13～P-17）；"
  "其中登录页为三类角色共用。页面编号与对应功能编号（第 2 章功能清单）通过最后一列关联。")
from proto_data import PAGE_ROWS, FIGS as PROTO_FIGS  # noqa: E402
_page_rows = []
for r in PAGE_ROWS:
    # 页面编号, 页面名称, 入口, 主要元素, 主要操作, 对应功能编号, 负责人
    _page_rows.append([r[0], r[1], r[3], r[4], r[5], r[6], "章钧"])
add_table(["页面编号", "页面名称", "入口", "主要元素", "主要操作", "功能编号", "负责人"], _page_rows,
          widths=[1.3, 1.65, 2.15, 3.95, 2.7, 1.45, 1.3], size=7.5,
          caption_text="表3.5.1 页面清单（共 17 个页面）", header_size=7.5)
P("注：页面编号（P-01～P-17）与功能编号（P-01～P-05、D-01～D-04、A-01～A-06）为两套独立编号，二者以「功能编号」列关联；"
  "「患者（免登录可看）」页面由 AuthFilter 白名单放行，涉及提交的 P-06、P-09、P-10 必须登录。")

h3("3.5.2 标注约定与图例")
P("① 橙色圆标（1～12）：标注序号，与每幅图下方「标注说明」表一一对应；② 灰色色块：未实现 / 后续迭代功能（如微信一键登录、发票 PDF 下载、真实支付网关）；"
  "③ 绿色徽标或绿字：正常状态（有号、已缴、正常出诊）；④ 橙色徽标或橙字：待处理状态（未缴、待就诊、挂号费）；"
  "⑤ 灰色徽标或置灰按钮：不可用状态（已约满）；⑥ 红色提示条：失败 / 错误提示。")
P("原型图共 7 幅，覆盖登录页（表单）、科室选择页（列表）、排班与余号页（列表 + 状态）、后台统计看板（后台管理页）、"
  "确认挂号页（详情 + 表单）、我的缴费页（列表 + 分页 + 状态）与支付确认页（表单）。")

h3("3.5.3 原型图（共 7 幅）")
_CN_NUM = ["一", "二", "三", "四", "五", "六", "七"]
for _i, _fg in enumerate(PROTO_FIGS):
    h4("（%s）%s %s" % (_CN_NUM[_i], _fg["pid"], _fg["name"]))
    P(_fg["desc"])
    add_fig(_fg["img"], "%s %s %s" % (_fg["num"], _fg["pid"], _fg["name"]), 14.2)
    add_table(["序号", "类型", "标注说明"], [list(x) for x in _fg["notes"]],
              widths=[0.9, 1.6, 12.15], size=7.8,
              caption_text="表3.5.%d %s 标注说明" % (_i + 2, _fg["num"]))

# ============================ 第4章 测试 ============================
chapter("第4章  测试用例及测试报告")
P("为了保证系统已实现的功能达到任务目标、业务流程正确、运行稳定、缺陷率处于可接受范围，在开发过程中对工具类、Service 业务规则、SQL 并发控制及完整业务链路进行了测试。"
  "单元测试采用 JUnit 5 自动化测试（src/test/java，共 6 个测试类 20 条用例），集成测试采用人工输入值与真实 Tomcat + MySQL 环境验证。")

sec("4.1 单元测试计划")
P("单元测试以方法/函数为对象，重点验证工具类算法、输入校验规则、支付方式白名单与金额计算等不依赖页面的纯逻辑。")
add_meta_table(
    [("单元测试范围", "核心工具类与业务 Service 方法（工具类 4 个测试类、UserService、BillService）"),
     ("单元测试方法", "JUnit 5 自动化测试（@Test 断言）+ 人工构造边界值与非法输入"),
     ("单元测试环境", "IntelliJ IDEA 2024.1，JDK 17，JUnit 5.10.2，Windows 10/11，MySQL 8.0（仅数据库相关用例）"),
     ("将产生的文档", "单元测试用例、单元测试报告（见 4.3 节）")],
    ["单元测试任务 / 优先级", "要测试的功能", "预期结果", "进度日期", "实际日期", "负责人"],
    [
        ["高：MD5UtilTest", "加盐规则 MD5(\"123456:\" + 用户名) 固定向量校验", "结果与数据库初始密码一致", "12-12", "12-13", "章钧"],
        ["高：MD5UtilTest", "空串与中文密码加密稳定性", "返回 32 位小写十六进制", "12-12", "12-13", "章钧"],
        ["中：CsvUtilTest", "字段含逗号、双引号、换行时的转义", "双引号包裹并双写引号，行分隔正确", "12-12", "12-13", "章钧"],
        ["中：JsonUtilTest", "成功/失败 JSON 响应拼接", "输出合法 JSON，中文不被转义", "12-12", "12-13", "章钧"],
        ["中：PageTest", "总条数/每页条数计算总页数、页码边界", "边界（0 条、整除、首页/末页）结果正确", "12-12", "12-14", "章钧"],
        ["高：UserServiceValidationTest", "用户名长度与重复、密码长度、两次密码不一致、手机号/身份证格式校验", "非法输入抛出 BizException 并给出友好提示", "12-13", "12-14", "章钧"],
        ["高：BillServiceTest", "支付方式白名单（支付宝/微信/现金）校验", "非法方式抛出「请选择支付方式」", "12-13", "12-14", "章钧"],
        ["中：BillServiceTest", "支付方式枚举转中文文本", "CASH→现金、ALIPAY→支付宝、WECHAT→微信", "12-13", "12-14", "章钧"],
        ["高：RegisterService/SlotDao", "CAS 扣号 SQL 与唯一索引并发约束", "并发抢同一号源只成功 1 次", "12-14", "12-14", "章钧"],
        ["中：AppointmentDao", "状态条件更新（取消/接诊/完成）", "旧状态不匹配时影响行数为 0", "12-14", "12-14", "章钧"],
    ],
    widths=[3.2, 3.6, 3.2, 1.4, 1.4, 1.2], size=8.5, caption_text="表4.1 单元测试计划表")

sec("4.2 集成测试计划")
P("集成测试以完整业务链路为对象，在真实 Tomcat 10.1 + MySQL 8.0 环境中验证 Servlet → Service → DAO → 数据库 → JSP 的协作。")
add_meta_table(
    [("集成测试范围", "患者端、医生端、后台管理端全部核心业务流程"),
     ("集成测试方法", "人工输入值 + HTTP 请求自动化脚本验证响应码、页面文本与数据库结果"),
     ("集成测试环境", "IntelliJ IDEA 2024.1，Tomcat 10.1，MySQL 8.0，Windows 10/11，Navicat，Chrome/Edge 浏览器"),
     ("将产生的文档", "集成测试用例、集成测试报告（见 4.4 节）")],
    ["集成测试任务 / 优先级", "要测试的功能", "预期结果", "进度日期", "实际日期", "负责人"],
    [
        ["高：注册登录模块", "未登录访问受保护页面被拦截跳登录，注册成功自动登录回原页面", "true", "12-14", "12-14", "章钧"],
        ["高：挂号-缴费闭环", "浏览科室→医生→排班→确认挂号→跳「我的缴费」→支付宝支付成功", "true", "12-14", "12-14", "章钧"],
        ["高：接诊-开方闭环", "医生工作台接诊→保存病历与处方→生成处方费账单→结束就诊", "true", "12-14", "12-15", "章钧"],
        ["高：并发防超卖", "同一号源并发预约只生成 1 张预约单，其余提示已被抢", "true", "12-14", "12-14", "章钧"],
        ["中：排班与号源", "新增排班自动生成号源；重复排班被唯一索引拒绝；已有预约时禁止删除班次", "true", "12-14", "12-14", "杨旺"],
        ["中：就诊人与缴费权限", "就诊人添加出生日期留空不报错；支付他人账单被拒绝；非法支付方式被拒绝", "true", "12-14", "12-15", "杨旺"],
        ["中：后台科室/医生管理", "科室与医生增删改查、头像上传；删除有引用的科室/医生被友好拦截", "true", "12-14", "12-15", "杨旺"],
        ["中：收费管理只读", "后台收费列表显示患者所选支付方式、时间与发票号，无手动收费按钮", "true", "12-15", "12-15", "杨旺"],
        ["中：统计与导出", "统计看板指标、三张图表及 CSV 导出文件正确", "true", "12-15", "12-15", "杨旺"],
        ["中：数据库外键", "24 个外键拦截非法删除；主从表级联删除正常", "true", "12-15", "12-15", "章钧"],
    ],
    widths=[3.0, 4.6, 2.0, 1.4, 1.4, 1.2], size=8.5, caption_text="表4.2 集成测试计划表")

sec("4.3 单元测试报告")
P("20 条单元测试用例全部通过（JUnit 5 运行结果：20/20 通过，0 失败、0 跳过）。以下按模块给出主要测试记录。")
add_meta_table(
    [("模块名称", "com.hnkj.hospital.util 工具类（MD5Util、CsvUtil、JsonUtil、Page）"),
     ("代码审核人员", "章钧"),
     ("单元测试工作量（天）", "0.5 天")],
    ["模块名/函数名", "输入数据（正常/异常）", "期望结果", "实际结果", "备注"],
    [
        ["MD5Util.encode(\"123456\", \"admin\")", "正常：用户名 admin，明文 123456", "562a1b5583ae0170d5a78f0bc97b2cbe", "562a1b5583ae0170d5a78f0bc97b2cbe", "与数据库初始密码一致"],
        ["MD5Util.encode(\"\", \"\")", "异常：空明文、空盐", "返回 32 位合法十六进制串，不抛异常", "与预期一致", "空输入容错"],
        ["CsvUtil.escape(\"a,b\")", "正常：字段含逗号", "输出 \"a,b\"（双引号包裹）", "与预期一致", "导出挂号明细"],
        ["CsvUtil.escape(\"他说\"\"你好\"\"\")", "异常：字段含双引号", "双引号翻倍并整体包裹", "与预期一致", "防 CSV 公式/结构破坏"],
        ["JsonUtil.ok(\"msg\", \"中文\")", "正常：中文消息", "{\"code\":0,\"msg\":\"中文\"} 格式合法", "与预期一致", "响应输出 UTF-8"],
        ["Page.of(0, 1, 10)", "边界：总数为 0", "总页数 1，list 为空", "与预期一致", "空列表分页"],
        ["Page.of(56, 6, 10)", "边界：整除与末页", "总页数 6，第 6 页条数 6", "与预期一致", "排班列表分页"],
    ],
    widths=[3.8, 2.6, 3.2, 2.6, 2.2], size=8, caption_text="表4.3.1 工具类模块单元测试报告")

add_meta_table(
    [("模块名称", "UserService / BillService 业务校验"),
     ("代码审核人员", "章钧"),
     ("单元测试工作量（天）", "0.5 天")],
    ["模块名/函数名", "输入数据（正常/异常）", "期望结果", "实际结果", "备注"],
    [
        ["UserService.register", "正常：新用户名、6 位密码、两次一致、合法手机号与身份证", "注册成功返回用户，密码为加盐 MD5", "与预期一致", "注册自动建就诊人（集成测）"],
        ["UserService.register", "异常：用户名已存在（admin）", "提示「用户名已存在」", "与预期一致", "应用层先校验 + 唯一索引兜底"],
        ["UserService.register", "异常：两次密码不一致", "提示「两次输入的密码不一致」", "与预期一致", "表单服务端复验"],
        ["UserService.register", "异常：手机号 10 位 / 身份证 17 位", "提示格式不正确", "与预期一致", "正则校验"],
        ["UserService.register", "异常：密码少于 6 位", "提示密码长度不足", "与预期一致", "安全策略"],
        ["BillService.payByPatient", "异常：支付方式 ASDF", "抛出 BizException「请选择支付方式」", "与预期一致", "白名单：CASH/ALIPAY/WECHAT"],
        ["BillService.payWayText", "正常：CASH / ALIPAY / WECHAT", "返回 现金 / 支付宝 / 微信", "与预期一致", "页面与后台展示"],
        ["BillService.payByPatient", "异常：账单已缴（pay_status=1）", "提示「无需重复支付」", "与预期一致", "防重复支付"],
        ["BillService.payByPatient", "异常：账单不属于当前账号", "提示「这不是您的账单，无权支付」", "与预期一致", "越权校验"],
    ],
    widths=[3.8, 2.6, 3.2, 2.6, 2.2], size=8, caption_text="表4.3.2 用户与缴费业务模块单元测试报告")

sec("4.4 集成测试报告")
P("集成测试在临时部署的 Tomcat 10.1 实例（独立端口）上执行，通过 HTTP 请求模拟浏览器操作，并与数据库记录逐项核对，核心流程全部符合预期。")
add_table(
    ["功能点", "用例 / 编号", "输入", "预期结果", "测试结果", "失败原因"],
    [
        ["权限拦截", "UC-01 / 2.3.1.1", "未登录 GET /admin/dept/list、/patient/appointments", "302 重定向到登录页并带 redirect 参数", "符合预期", "—"],
        ["患者注册自动登录", "UC-02 / 2.3.1.2", "POST /auth/doRegister 携带 redirect=/patient/confirm?scheduleId=xx", "注册成功自动登录并 302 跳回确认挂号页", "符合预期", "—"],
        ["免登录浏览", "UC-03 / 2.3.1.3", "GET /patient/depts、/patient/doctors?deptId=1、/patient/schedule", "200 正常展示科室、15 位内科医生与余号", "符合预期", "—"],
        ["预约挂号→缴费", "UC-04 / 2.3.1.4", "患者 patient1 选中未来空闲号源，提交 /patient/book 后跳我的缴费，选择 ALIPAY 支付", "预约单 BOOKED，账单未缴→已缴并生成发票号，跳转提示成功", "符合预期", "—"],
        ["重复/冲突预约拦截", "UC-04 异常", "同一就诊人同一天同一时段再次挂号", "提示「该就诊人当天该时段已有预约，请先取消原预约」", "符合预期", "—"],
        ["并发防超卖", "UC-04 并发", "两线程同时对同一号源执行 takeSlot(CAS)", "仅 1 个线程影响行数 1，另一个得到 0 并提示已被抢", "符合预期", "—"],
        ["医生接诊开方", "UC-05 / 2.3.2.2-2.3.2.4", "doctor 接诊→保存 1 份病历 2 行处方→结束就诊", "预约 FINISHED、号源已就诊、病历/处方/明细/处方费账单正确生成", "符合预期", "—"],
        ["支付权限与方式校验", "UC-06 / 2.3.1.7", "POST /patient/doPay 传他人账单 id、传 payWay=BITCOIN", "分别提示「无权支付」「请选择支付方式」，数据不变", "符合预期", "—"],
        ["就诊人出生日期留空", "UC-07 / 2.3.1.6", "POST /patient/addPatient 中 birth 为空串", "正常入库（转 NULL），提示就诊人已添加", "符合预期", "—（修复前 MySQL 严格模式报错，已转 null 修复）"],
        ["外键与删除保护", "UC-08 / 2.3.3.2", "尝试删除有排班的科室、有号源的排班、有预约的医生", "数据库外键 RESTRICT 拦截；科室删除页面提示「该科室下还有医生/排班」", "符合预期", "—"],
        ["后台收费只读", "UC-09 / 2.3.3.5", "访问 /admin/bill/list?keyword=SF202612140004", "页面显示已缴、支付方式（支付宝）与发票号，无收费按钮", "符合预期", "—"],
        ["统计与导出", "UC-10 / 2.3.3.6", "访问 /admin/stat/index 并点击导出 CSV", "指标卡与图表有数据，CSV 含 UTF-8 BOM 可正常打开", "符合预期", "—"],
    ],
    widths=[2.2, 1.8, 3.4, 3.6, 1.6, 1.8], size=8, caption_text="表4.4 全系统集成测试报告")

# ============================ 第5章 系统安装及操作手册 ============================
chapter("第5章 系统安装及操作手册")
sec("5.1 系统安装")
h3("5.1.1 开发平台")
P("开发软件：IntelliJ IDEA 2024.1（Ultimate）、Navicat Premium 16、Apache Maven 3.9、Git。")
P("数据库：MySQL 8.0（InnoDB、utf8mb4 字符集）。")
P("服务器：Apache Tomcat 10.1（Jakarta EE 命名空间），本地开发部署（也可部署至云服务器）。")
P("运行环境：JDK 17（Tomcat 10.1 要求 JDK 11+，本项目使用 JDK 17）。")
h3("5.1.2 使用技术架构")
P("系统采用经典 MVC 三层架构：")
P("（1）视图层（View）：JSP + EL + JSTL 3.0，公共头部/导航/分页抽取为 jspf 片段，CSS 统一样式；")
P("（2）控制层（Controller）：Servlet 6.0，BaseServlet 统一按 action/pathInfo 反射分发到具体方法，负责参数校验、调用 Service、forward/redirect；")
P("（3）业务层（Service）：8 个 Service 类，事务边界全部在 Service（同一 Connection、setAutoCommit(false)、commit/rollback）；")
P("（4）数据访问层（DAO）：原生 JDBC + PreparedStatement 预编译，BaseDao 封装通用查询/更新模板，HikariCP 连接池管理连接；")
P("（5）横切组件：EncodingFilter（UTF-8 编码）、AuthFilter（登录与角色权限拦截，白名单放行患者只读页）、AppContextListener（启动初始化连接池）、OnlineCountListener（在线登录人数统计）。")
P("核心技术要点：号源扣减采用乐观锁 CAS（`UPDATE t_slot SET status=1, version=version+1 WHERE id=? AND status=0 AND version=?`）+ 唯一索引 uk_appt_slot 双重防止超卖；"
  "预约单状态迁移全部使用带原状态条件的 UPDATE；密码使用 MD5(明文 + \":\" + 用户名) 加盐存储；所有 SQL 参数全部使用占位符绑定，杜绝 SQL 注入。")
h3("5.1.3 硬件环境")
P("推荐配置：Intel i5 2.5GHz 以上处理器；内存 8GB 以上（最低 4GB）；硬盘可用空间 20GB 以上；显示器分辨率 1366×768 及以上。")
h3("5.1.4 软件环境")
P("操作系统：Windows 10/11（或支持 JDK 17 的 Linux/macOS）。")
P("服务器：Apache Tomcat 10.1.x（必须为 10.x，Tomcat 9 使用 javax 命名空间无法部署本项目的 jakarta 工程）。")
P("数据库：MySQL 8.0（服务名 MySQL80 启动）；客户端 Navicat Premium 或 MySQL 命令行。")
P("浏览器：Chrome / Edge 最新版（需启用 JavaScript，用于确认页与处方动态行交互）。")
h3("5.1.5 系统部署、维护要求")
P("（1）建库：用 Navicat 打开项目根目录 16-医院门诊预约挂号系统-db.sql，全选执行。脚本会创建 hospital_registration 库、12 张表（含 24 个外键、"
  "每表 create_time/update_time）、每张表不少于 5 条初始数据，并自动为 6 位医生生成「今天起 7 天」上午/下午的排班与号源，末尾会打印 12 张表行数供核对。")
P("（2）配置数据库连接：修改 src/main/resources/db.properties 中的 jdbc.username 与 jdbc.password 为本机 MySQL 账号密码（默认 url 为 jdbc:mysql://127.0.0.1:3306/hospital_registration?useUnicode=true&characterEncoding=utf8&serverTimezone=Asia/Shanghai&useSSL=false&allowPublicKeyRetrieval=true）。")
P("（3）IDEA 部署运行：File → Open 打开项目根目录（识别 pom.xml）→ Project SDK 选择 JDK 17 → Run → Edit Configurations → + → Tomcat Server → Local，"
  "Application server 选 Tomcat 10.1（主目录指向本机 apache-tomcat10）→ Deployment 添加 Artifact `hospital-registration:war exploded`，Application context 填 `/hospital-registration` → 启动。"
  "控制台出现「连接池初始化成功」与「[AppContextListener] 系统启动完成」即部署成功，浏览器访问 http://localhost:8080/hospital-registration/。")
P("（4）日常维护：修改代码后在 IDEA 中「构建 → 重新构建项目（Build Artifacts）」并重启 Tomcat；浏览器若仍显示旧样式需 Ctrl+F5 强制刷新（CSS 链接已带版本参数）；"
  "数据库备份使用 mysqldump -uroot -p hospital_registration > backup.sql；如需重置演示数据，可在 python 环境执行 tools/seed_demo.py（--force 清空重建演示数据，执行前先备份）。"
  "日志与排错：启动失败先看控制台/日志中是否有「Access denied for user」或「数据库连接池初始化失败」；JSP 中文乱码需检查 web.xml 的 jsp-config 是否同时覆盖 *.jsp 与 *.jspf，并确保 JVM 编码为 UTF-8。")

sec("5.2操作手册")
P("演示账号（初始密码均为 123456）：患者 patient1 / patient2 / patient3；医生 zhaoyi（赵一，呼吸内科）、qianer（钱二，消化内科）、sunsan（孙三，骨科）、liwu（李四，儿科）等；管理员 admin。")
h3("5.2.1 登录")
P("说明：系统默认首页为患者挂号首页（未登录也可浏览科室、医生与排班，体现「先看号、再注册」的真实医院流程）。当未登录患者点击「去预约」、进入「我的预约/我的缴费/就诊人管理」时，"
  "AuthFilter 会重定向到登录页并记录原地址（redirect 参数）；登录或注册成功后自动回到刚才要访问的页面。登录页如图 5.2.1 所示。")
add_fig("fig3-6_proto_login.png", "图5.2.1 登录页面", 10.5)
P_bold("功能详述：", "")
P("1、验证码：登录时输入账号、密码后需填写图中 4 位图形验证码；看不清可点击验证码图片刷新。验证码由 CaptchaUtil 使用 AWT 绘制并存入 Session，带过期时间。")
P("2、登录：点击「登录」提交 /auth/doLogin，服务端按 MD5(明文 + \":\" + 用户名) 校验密码，并校验验证码；通过后按角色跳转到对应首页（患者端 /patient/depts、医生端 /doctor/workbench、管理端 /admin/stat/index），"
  "失败则在登录页顶部提示账号或密码错误/验证码错误，并记录 FAIL 登录日志。")
P("3、注册：点击「立即注册」进入注册页，填写用户名、密码、确认密码、真实姓名、手机号、身份证号、性别；"
  "若由挂号页被拦截跳转而来，注册成功后自动登录并直接回到原确认挂号页，无需再次登录。")
h3("5.2.2 患者挂号与取消预约")
P("1、选择科室：患者端首页以卡片展示一级科室（内科、外科、儿科、皮肤科、五官科、口腔科、妇科），卡片上显示科室位置、简介与在岗医生数，点击进入医生列表；"
  "点击一级科室（如内科）会同时列出其呼吸内科、消化内科等二级科室的全部医生。")
add_fig("fig3-7_proto_depts.png", "图5.2.2 患者端科室选择页面", 11.5)
P("2、选择医生与排班：在医生列表选择医生进入排班页，页面按未来 7 天列出上午/下午班次的挂号费与余号；余号为 0 时「去预约」按钮置灰。")
add_fig("fig3-8_proto_schedule.png", "图5.2.3 排班与余号选择页面", 11.5)
P("3、确认挂号：点击可预约班次进入确认页，核对医生、科室、日期、时段、号序、挂号费，选择就诊人（可在「就诊人管理」提前添加父母/子女），点击「确认挂号」。"
  "系统在同一事务内完成 CAS 占号、写预约单、生成挂号费账单；成功后提示预约单号与就诊序号并跳转「我的缴费」。")
P("4、我的预约与取消：进入「我的预约」可按状态筛选分页查看；状态为「已预约」的记录可点「取消预约」，系统退回号源、把挂号费账单置为已退并记录取消时间；"
  "已就诊/已完成的预约不可取消。页面顶部若有未缴费用会提示「您有 N 笔费用待缴纳 → 去缴费」。")
h3("5.2.3 就诊人管理与我的缴费")
P("1、就诊人管理：点击顶部「就诊人管理」可查看/新增/编辑/删除当前账号下的就诊人（姓名、身份证、性别、出生日期、手机号、与本人关系）；"
  "身份证在列表中按前 3 位后 4 位脱敏显示；出生日期可留空，留空按 NULL 入库；同一账号下相同身份证不允许重复建档。")
P("2、我的缴费：进入「我的缴费」查看全部账单（未缴排前），每行显示收费单号、项目（挂号费/处方费）、科室与医生、就诊人、金额、状态；"
  "点未缴账单的「去支付」进入支付页，页面大字显示应付金额并提供三张支付方式卡片：支付宝（手机扫码）、微信支付（手机扫码）、现金（到院窗口）；"
  "选择后点击「确认支付」，系统校验支付方式与账单归属、带 pay_status=0 条件更新为已缴并生成发票号 FP+时间戳，处方费会同步把处方置为已缴费。"
  "已缴账单再次打开会提示「无需支付」；尝试支付他人账单会被拒绝。")
h3("5.2.4 医生接诊与开处方")
P("1、医生工作台：医生登录后进入 /doctor/workbench，按日期与状态（已预约/已就诊/已完成/爽约）查看患者列表与待接诊人数。")
P("2、接诊：点击「接诊」后预约单由 BOOKED 变为 VISITED，同时号源标记为已就诊，并打开病历页；若患者已取消预约，系统提示状态不允许操作。")
P("3、书写病历与开处方：填写主诉、诊断、医嘱；在处方区填写药品名称、规格、数量、单价、用法用量（支持添加多行）；点击保存后系统由服务端按「数量×单价」汇总处方总额，"
  "保存处方主从表并生成处方费账单（未缴，患者端可见并缴费）。")
P("4、结束就诊：点击「结束就诊」后预约单由 VISITED 变为 FINISHED，回到工作台；统计看板中该医生的接诊量与完成数同步更新。")
h3("5.2.5 后台管理（科室、医生、排班与统计）")
P("1、统计看板：管理员登录后进入统计看板，顶部 5 个指标卡（今日挂号、近 7 天挂号、预约总数、已缴费金额、号源使用率），下方为挂号量趋势、状态分布、科室分布与医生工作量图表，右上角可导出 CSV。")
add_fig("fig3-9_proto_stat.png", "图5.2.4 后台统计看板", 11.5)
P("2、科室管理：树形展示一级/二级科室，支持新增、编辑、删除；删除前检查子科室、医生与排班引用，存在引用时给出友好提示并拒绝删除。")
P("3、医生管理：分页列表按科室、关键字、出诊状态筛选；新增/编辑医生时可绑定医生账号、选择科室、填写职称/擅长/简介/挂号费并上传头像（jpg/png ≤2MB）；已有排班的医生只能停诊不能删除。")
P("4、排班与号源：按医生与日期新增排班（上午/下午、号源数），保存后自动生成逐号号源；同一医生同一天同一时段不能重复排班；排班列表可查看号源明细（号序、状态、版本号），"
  "支持停诊/恢复与删除空班次（已有患者预约时只能停诊）。")
P("5、收费管理：按缴费状态筛选查看全部收费单（挂号费 + 处方费），显示患者自助缴费时选择的支付方式、缴费时间与发票号，页面不再提供手动收费按钮，仅做查询与统计。")

# ============================ 结束语 ============================
chapter("结束语")
P("本项目按照企业应用开发实训的要求，完成了「医院门诊预约挂号系统」从需求分析、系统设计、数据库设计、编码实现到测试与部署的全过程。"
  "系统采用 Servlet 6.0 + JSP/EL/JSTL 3.0 + 原生 JDBC + HikariCP 的经典 Java Web 技术栈，在不使用 Spring/MyBatis 等框架的前提下，"
  "通过分层架构、统一的请求分发与事务边界、Filter/Listener 横切组件以及 24 个数据库外键约束，实现了患者端、医生端和后台管理端的完整业务闭环。")
P("通过本次实训，小组成员重点掌握并实践了以下能力：① 数据库设计能力——从 E-R 图到 12 张表的字段、索引、唯一约束与外键约束设计，理解了唯一索引与乐观锁在并发场景下防止号源超卖的原理；"
  "② JDBC 事务与并发控制——挂号、取消、接诊、保存处方四处事务边界的设计与回滚；③ Servlet/JSP 的 MVC 分层与 JSTL/EL 页面开发；"
  "④ 权限与安全——AuthFilter 统一登录与角色拦截、密码加盐 MD5、PreparedStatement 防 SQL 注入；⑤ 测试与工程化——JUnit 5 单元测试、集成测试、部署与问题排查。")
P("当然，系统仍有可以继续完善的方向：例如对接真实的支付宝/微信支付与消息通知、增加退号改约与停诊自动改约流程、引入药品库存与药房发药模块、"
  "增加 Redis 缓存热点号源与更完善的并发压力测试等。我们将在后续学习中继续优化，不断提升工程实践能力。")

doc.save(OUT)
print("saved:", OUT)

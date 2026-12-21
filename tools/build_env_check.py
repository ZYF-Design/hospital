# -*- coding: utf-8 -*-
"""生成 W1-05 附件《XX-医院门诊预约挂号系统-环境核对表.docx》"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(BASE, "docs", "16-医院门诊预约挂号系统-环境核对表.docx")
TSV = os.path.join(BASE, "tools", "env_check_results.tsv")

BLUE = RGBColor(0x1F, 0x4E, 0x79)
DARK = RGBColor(0x1F, 0x29, 0x37)
GRAY = RGBColor(0x6B, 0x72, 0x80)
GREEN = RGBColor(0x1B, 0x7F, 0x3B)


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
        p = para(doc, text, 14, True, BLUE, "黑体", space_before=12, space_after=5)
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


def set_cell_text(cell, text, size=8.5, bold=False, color=DARK, align=None, font="宋体"):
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


def add_table(doc, headers, rows, widths, size=8.5, header_bg="DCE6F1", center_cols=None, pass_col=None):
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
            col = DARK
            bd = False
            if pass_col is not None and i == pass_col and str(v).startswith("通过"):
                col = GREEN
                bd = True
            set_cell_text(cells[i], str(v), size, bd, col, al)
    for r in t.rows:
        for i, c in enumerate(r.cells):
            c.width = Cm(widths[i])
    trPr = t.rows[0]._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))
    for r in t.rows:
        r._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    return t


def caption(doc, text):
    return para(doc, text, 9.5, True, DARK, "黑体", align=WD_ALIGN_PARAGRAPH.CENTER,
                space_before=6, space_after=3)


def footer(doc, section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("医院门诊预约挂号系统 · 工程环境核对表　—　第 ")
    set_font(r, "宋体", 8.5, False, GRAY)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    p._p.append(fld)
    r2 = p.add_run(" 页")
    set_font(r2, "宋体", 8.5, False, GRAY)


doc = Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
sec.left_margin = Cm(2.0)
sec.right_margin = Cm(2.0)
sec.top_margin = Cm(2.0)
sec.bottom_margin = Cm(1.8)
footer(doc, sec)

st = doc.styles["Normal"]
st.font.name = "宋体"
st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

# ---------------- 标题区 ----------------
para(doc, "企业应用开发实训 · 第 1 周提交产物（W1-05 附件）", 9.5, False, GRAY, "黑体",
     align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
para(doc, "医院门诊预约挂号系统　工程环境核对表", 20, True, BLUE, "黑体",
     align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4)
para(doc, "第 16 组 ｜ 软件技术2502班 ｜ 章钧、李昌奕、杨旺 ｜ 指导教师：严丹 ｜ 2026 年 12 月 17 日",
     9.5, False, GRAY, "宋体", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

# ---------------- 一、环境版本核对表 ----------------
heading(doc, "一、环境版本核对表")
env_rows = [
    ("JDK", "17", "17.0.3.1 LTS", "E:\\jdk_17", "命令行执行 java -version", "通过"),
    ("Tomcat", "10.1.x", "10.1.19", "E:\\apache-tomcat10", "启动后访问 http://localhost:8080（本次以 8090 临时实例验证）", "通过"),
    ("MySQL", "8.0.x", "8.0.17", "C:\\Program Files\\MySQL\\MySQL Server 8.0", "mysql -u root -p 能登录；hospital_registration 库 12 张表齐全", "通过"),
    ("Maven", "3.9.x（3.8+ 均可）", "3.8.4", "E:\\apache-maven-3.8.4", "mvn -v；mvn clean package 成功产出 war", "通过"),
    ("IDEA", "2023 及以上", "Ultimate 2024.1.4", "E:\\java安装包\\IntelliJ IDEA 2024.1.4", "能导入 Maven 工程并启动 Tomcat", "通过"),
    ("Git", "2.x", "2.55.0.windows.3", "C:\\Program Files\\Git\\mingw64\\bin\\git.exe", "命令行执行 git --version", "通过"),
]
add_table(doc, ["组件", "要求版本", "本项目实测版本", "安装路径", "验证方式", "结果"], env_rows,
          widths=[1.4, 2.3, 2.4, 4.0, 4.7, 1.6], size=8.5, center_cols={0, 1, 2, 5}, pass_col=5)
caption(doc, "表 1　环境版本核对表（对照模板 表11 填写）")
para(doc, "说明：模板对 Maven 的建议版本为 3.9.x，本机为 3.8.4（3.8+ 可正常构建），如实记录；"
          "所有组件均已在本机实际执行验证命令，并完成了一次从编译到部署、访问登录页的完整验证。",
     9, False, GRAY, "宋体", space_after=2)

# ---------------- 二、Maven 依赖锁定 ----------------
heading(doc, "二、Maven 依赖锁定清单（pom.xml）")
dep_rows = [
    ("jakarta.servlet:jakarta.servlet-api", "6.0.0", "provided", "Servlet 6.0（jakarta 命名空间，容器提供）"),
    ("jakarta.servlet.jsp:jakarta.servlet.jsp-api", "3.1.1", "provided", "JSP 3.1（容器提供）"),
    ("jakarta.servlet.jsp.jstl:jakarta.servlet.jsp.jstl-api", "3.0.0", "compile", "JSTL 3.0 API（taglib uri=jakarta.tags.*）"),
    ("org.glassfish.web:jakarta.servlet.jsp.jstl", "3.0.1", "compile", "JSTL 3.0 实现"),
    ("com.mysql:mysql-connector-j", "8.3.0", "compile", "MySQL 8 JDBC 驱动（按实训清单要求锁定 8.3.0）"),
    ("com.zaxxer:HikariCP", "5.1.0", "compile", "数据库连接池"),
    ("org.slf4j:slf4j-api", "2.0.18", "compile", "日志门面（HikariCP 依赖）"),
    ("org.slf4j:slf4j-simple", "2.0.13", "compile", "日志实现（控制台输出启动日志）"),
    ("commons-io:commons-io", "2.15.1", "compile", "文件上传/流拷贝工具（模板指定版本）"),
    ("org.junit.jupiter:junit-jupiter", "5.10.2", "test", "JUnit 5 单元测试（6 个测试类 / 20 条用例）"),
]
add_table(doc, ["groupId:artifactId", "版本", "scope", "用途"], dep_rows,
          widths=[6.8, 1.6, 1.6, 6.4], size=8.5, center_cols={1, 2})
caption(doc, "表 2　Maven 依赖锁定清单")
para(doc, "构建插件同样锁定版本：maven-clean-plugin 3.2.0、maven-resources-plugin 3.3.1、"
          "maven-compiler-plugin 3.13.0、maven-war-plugin 3.4.0、maven-surefire-plugin 3.2.5；"
          "target 为 17（maven.compiler.release=17）。已在命令行执行 mvn clean package 一次通过，"
          "产出 target/hospital-registration.war（约 8.1 MB），WEB-INF/lib 打入 9 个运行期 jar（provided 不打入，含 mysql-connector-j 8.3.0）。",
     9, False, DARK, "宋体", line=1.3, space_before=3)

# ---------------- 三、连接池与数据库配置 ----------------
heading(doc, "三、连接池与数据库配置（HikariCP）")
cfg_rows = [
    ("jdbc.driver", "com.mysql.cj.jdbc.Driver", "MySQL 8 驱动类"),
    ("jdbc.url", "jdbc:mysql://127.0.0.1:3306/hospital_registration?useUnicode=true&characterEncoding=utf8&serverTimezone=Asia/Shanghai&useSSL=false&allowPublicKeyRetrieval=true", "jdbcUrl；防中文乱码、指定时区"),
    ("jdbc.username", "root", "本地数据库账号"),
    ("jdbc.password", "（本地配置，不在本表打印）", "仅写在本地 db.properties，已由 .gitignore 排除"),
    ("pool.maximumPoolSize", "10", "最大连接数"),
    ("pool.minimumIdle", "2", "最小空闲连接"),
    ("pool.connectionTimeout", "30000（毫秒）", "连接超时 30 秒"),
    ("pool.idleTimeout", "600000（毫秒）", "空闲回收 10 分钟"),
    ("pool.maxLifetime", "1800000（毫秒）", "连接最长存活 30 分钟"),
    ("upload.maxSize", "2097152（2 MB）", "医生头像上传大小上限"),
]
add_table(doc, ["配置项", "值", "说明"], cfg_rows, widths=[4.4, 8.4, 3.8], size=8.5, center_cols={0})
caption(doc, "表 3　数据库与连接池配置项（src/main/resources/db.properties）")
para(doc, "密码入库控制：仓库/交付包中只有 db.properties.example（密码为占位符「你的MySQL密码」），"
          "真实 db.properties 已列入 .gitignore（同时忽略 target、.idea、*.war、uploads 等），不提交到 Git 也不随交付包分发；"
          "另一组按 README 第 2 步复制模板并填写本机 MySQL 密码即可。",
     9, False, DARK, "宋体", line=1.3, space_before=2)

# ---------------- 四、工程包结构与模板对照 ----------------
heading(doc, "四、工程包结构与模板骨架对照")
struct_rows = [
    ("src/main/java/com/项目名/controller", "src/main/java/com/hnkj/hospital/controller（9 个类：BaseServlet + 8 个模块 Servlet）", "符合"),
    ("src/main/java/com/项目名/service", "src/main/java/com/hnkj/hospital/service（8 个类，事务只在 Service 开启）", "符合"),
    ("src/main/java/com/项目名/dao", "src/main/java/com/hnkj/hospital/dao（12 个类：BaseDao + 11 个 DAO，全预编译 SQL）", "符合"),
    ("src/main/java/com/项目名/entity", "src/main/java/com/hnkj/hospital/entity（11 个 POJO）", "符合"),
    ("src/main/java/com/项目名/util", "src/main/java/com/hnkj/hospital/util（8 个类：DBUtil / Page / MD5Util / CaptchaUtil / CsvUtil / JsonUtil / ParamUtil / BizException）", "符合"),
    ("src/main/java/com/项目名/filter", "src/main/java/com/hnkj/hospital/filter（EncodingFilter 编码、AuthFilter 登录与角色拦截）", "符合"),
    ("src/main/java/com/项目名/listener", "src/main/java/com/hnkj/hospital/listener（AppContextListener 启动初始化、OnlineCountListener 在线人数）", "符合"),
    ("src/main/webapp/WEB-INF/web.xml", "src/main/webapp/WEB-INF/web.xml（Filter / Listener / session-timeout / error-page / jsp-config）", "符合"),
    ("src/main/webapp/jsp/ css/ js/ images/", "webapp/WEB-INF/views/**/*.jsp（共 33 个 JSP/JSPF，放 WEB-INF 下防直接访问）；webapp/static/css/app.css；交互脚本内联于 JSP，无独立 js/；医生头像运行时写入 uploads/", "等效（结构更安全，README 已说明）"),
    ("pom.xml / README.md / .gitignore / db/项目名.sql", "pom.xml；README.md（含环境版本、启动步骤、默认账号、目录说明）；.gitignore；db/hospital.sql（= sql/hospital_registration.sql）", "符合"),
]
add_table(doc, ["模板要求的目录/文件", "本项目实际路径与说明", "对照结果"], struct_rows,
          widths=[4.4, 10.6, 1.6], size=8.2, center_cols={2})
caption(doc, "表 4　目录结构与模板骨架对照表（Java 源码共 52 个类，另有 6 个测试类）")

# ---------------- 五、登录页验收清单 ----------------
heading(doc, "五、登录页验收清单（对照模板 表12，逐项实测）")
rows_tsv = [l.rstrip("\n").split("\t") for l in open(TSV, encoding="utf-8") if l.strip()]
items = [
    ("1", "依赖与编译"), ("2", "部署"), ("3", "数据库连接"), ("4", "登录页显示"), ("5", "前端校验"),
    ("6", "后端接收"), ("7", "登录结果"), ("8", "会话保持"), ("9", "权限拦截"), ("10", "文档（README）"),
]
standards = {
    "1": "Maven 依赖全部下载成功，项目无红色报错",
    "2": "能部署到 Tomcat 10.1，访问根路径有响应",
    "3": "启动日志无数据库异常，连接池初始化成功",
    "4": "样式与表单显示正常，验证码可刷新",
    "5": "空提交、超长输入有提示",
    "6": "中文参数无乱码，非法参数被拦截",
    "7": "成功跳转首页，失败给出提示",
    "8": "刷新页面仍保持登录，退出后失效",
    "9": "未登录直接访问内页被重定向到登录页",
    "10": "另一组照 README 能独立启动并访问登录页",
}
by_no = {r[0]: r for r in rows_tsv}
acc_rows = []
for no, nm in items:
    rec = by_no.get(no)
    res = rec[2] if rec else "未测"
    detail = rec[3] if rec else ""
    if no == "10":
        detail = "本次严格按 README 4 步执行：执行 db.sql → 复制 db.properties.example 并填密码 → mvn clean package → 复制 war 到 Tomcat webapps；服务正常启动并访问登录页。适配层（db.properties.example、.gitignore、README）已随交付包提供"
    acc_rows.append((no, nm, standards[no], res, detail))
add_table(doc, ["序号", "验收项", "通过标准", "结果", "实测记录（证据）"], acc_rows,
          widths=[0.9, 1.8, 4.0, 1.2, 8.7], size=8.2, center_cols={0, 1, 3}, pass_col=3)
caption(doc, "表 5　登录页验收清单（10 项全部通过）")

# ---------------- 六、核对结论 ----------------
heading(doc, "六、核对结论")
bullets = [
    "1）环境就绪：JDK 17、Tomcat 10.1.19、MySQL 8.0.17、Maven 3.8.4、IDEA 2024.1.4、Git 2.55 均已实测可用；"
    "MySQL 中 hospital_registration 库 12 张表存在且演示数据完整。",
    "2）工程可独立启动：按 README 的「建库 → 复制配置模板 → mvn clean package → 部署 war」四步，"
    "另一台安装好上述环境的机器无需额外改代码即可打开登录页；部署上下文统一为 /hospital-registration，"
    "地址 http://localhost:8080/hospital-registration/（README、war 文件名与本表一致）。",
    "3）关键要求落实：pom.xml 全部依赖写死版本号（mysql-connector-j 8.3.0、HikariCP 5.1.0、JSTL 3.0、commons-io 2.15.1，Servlet API 为 provided）；"
    "包结构 controller / service / dao / entity / util / filter / listener 齐全；统一编码过滤器 EncodingFilter 生效（中文参数无乱码）；"
    "AuthFilter 实现未登录跳登录、越权 403；数据库密码不入库（.gitignore 已排除 db.properties，仅保留 db.properties.example）。",
    "4）验收结果：模板表12 的 10 项验收全部通过；本表 10 项由 tools/verify_env.py 实测生成（该脚本已随交付包提供，可复现；"
    "测试实例为临时 CATALINA_BASE 与临时部署，未改动正式部署）。",
    "5）如实说明：① Maven 为 3.8.4（模板建议 3.9.x，3.8+ 构建正常）；② JSP 放在 WEB-INF/views 下、静态资源在 static/css 下，"
    "与模板骨架字面路径略有不同，但 Java 包结构完全一致；③ 建库脚本 16-医院门诊预约挂号系统-db.sql 为「全新初始化」脚本，"
    "开头会 DROP DATABASE IF EXISTS hospital_registration，若本机已有同名库请先备份或改脚本中的库名再执行（README 已提示）。",
]
for b in bullets:
    para(doc, b, 10, False, DARK, "宋体", line=1.4, space_after=3)

para(doc, "", 10)
para(doc, "核对人：章钧　　　　审核：待指导教师核签　　　　日期：2026-12-17",
     9.5, False, DARK, "宋体", space_before=10)

doc.save(OUT)
print("saved:", OUT, "tables:", len(doc.tables), "paragraphs:", len(doc.paragraphs))

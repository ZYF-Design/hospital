# -*- coding: utf-8 -*-
"""docx 后处理：① 插入示意图 ② 按内容长度调整表格列宽 ③ 封面后分页"""
import os
import math
import docx
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.abspath(__file__))
DOCX = os.path.join(BASE, "医院门诊预约挂号系统-设计文档.docx")

FIGS = [
    ("图 2.1", "figs/fig2-1_usecase.png", 15.0),
    ("图 3.1", "figs/fig3-1_arch.png", 15.5),
    ("图 3.2", "figs/fig3-2_er.png", 15.5),
    ("图 3.3", "figs/fig3-3_class.png", 16.0),
    ("图 3.4", "figs/fig3-4_seq_book.png", 16.0),
    ("图 3.5", "figs/fig3-5_seq_visit.png", 16.0),
    ("图 3.6", "figs/fig3-6_proto_login.png", 11.0),
    ("图 3.7", "figs/fig3-7_proto_depts.png", 12.0),
    ("图 3.8", "figs/fig3-8_proto_schedule.png", 12.0),
    ("图 3.9", "figs/fig3-9_proto_stat.png", 12.0),
]

USABLE_CM = 21.0 - 2.4 - 2.2   # A4 宽 - 左右边距


def insert_figs(d):
    n = 0
    for p in list(d.paragraphs):
        t = p.text.strip()
        for prefix, rel, width in FIGS:
            if t.startswith(prefix):
                img = os.path.join(BASE, rel.replace("/", os.sep))
                if not os.path.exists(img):
                    print("缺图:", img)
                    continue
                holder = p.insert_paragraph_before()
                holder.alignment = WD_ALIGN_PARAGRAPH.CENTER
                holder.paragraph_format.space_before = Cm(0.25)
                holder.paragraph_format.space_after = Cm(0.1)
                holder.add_run().add_picture(img, width=Cm(width))
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                n += 1
                break
    return n


def set_widths(d):
    """按各列文本长度（开方后归一）分配列宽，避免首列被挤成竖排"""
    for tbl in d.tables:
        cols = len(tbl.columns)
        if cols < 2:
            continue
        # 固定表格布局，否则 Word 会按自适应重新分配列宽，设了也白设
        tbl.autofit = False
        tblPr = tbl._tbl.tblPr
        layout = OxmlElement("w:tblLayout")
        layout.set(qn("w:type"), "fixed")
        tblPr.append(layout)
        # ---- 字段设计表：固定列宽 + 8.5pt + 表头跨页重复，避免英文被挤成竖排 ----
        if cols == 7 and tbl.rows and tbl.rows[0].cells[0].text.strip() == "字段名":
            fw = [2.2, 2.15, 0.78, 2.95, 2.6, 2.42, 3.2]
            for i, w in enumerate(fw):
                tbl.columns[i].width = Cm(w)
                for cell in tbl.columns[i].cells:
                    cell.width = Cm(w)
            for row in tbl.rows:
                for cell in row.cells:
                    for p in cell.paragraphs:
                        pf = p.paragraph_format
                        pf.space_before = Pt(0)
                        pf.space_after = Pt(0)
                        pf.line_spacing = 1.0
                        pf.left_indent = Cm(0)
                        pf.right_indent = Cm(0)
                        pf.first_line_indent = Cm(0)
                        for r in p.runs:
                            r.font.size = Pt(8)
            mar = OxmlElement("w:tblCellMar")
            for side, wd in (("top", "10"), ("left", "60"), ("bottom", "10"), ("right", "60")):
                el = OxmlElement("w:" + side)
                el.set(qn("w:w"), wd)
                el.set(qn("w:type"), "dxa")
                mar.append(el)
            tblPr.append(mar)
            trPr = tbl.rows[0]._tr.get_or_add_trPr()
            trPr.append(OxmlElement("w:tblHeader"))
            continue
        weights = []
        for c in range(cols):
            lens = []
            for r in range(min(len(tbl.rows), 8)):
                try:
                    txt = tbl.cell(r, c).text.strip()
                except Exception:
                    txt = ""
                lens.append(len(txt))
            avg = sum(lens) / max(1, len(lens))
            weights.append(max(1.0, math.sqrt(avg)))
        total = sum(weights)
        for i, w in enumerate(weights):
            cm = USABLE_CM * w / total
            cm = max(1.2, min(cm, USABLE_CM - 1.2 * (cols - 1)))
            tbl.columns[i].width = Cm(cm)
            for cell in tbl.columns[i].cells:
                cell.width = Cm(cm)


def break_after_cover(d):
    for p in d.paragraphs:
        if "完成日期" in p.text:
            p.add_run().add_break(WD_BREAK.PAGE)
            return True
    return False


def page_number(d):
    """页脚居中页码"""
    for section in d.sections:
        footer = section.footer
        p = footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        fld = OxmlElement("w:fldSimple")
        fld.set(qn("w:instr"), "PAGE")
        p._p.append(fld)


def clean_placeholders(d):
    """删掉转换器留下的 <image: xxx.png> 占位段落"""
    import re
    n = 0
    for p in list(d.paragraphs):
        if re.match(r"^<image:.*>$", p.text.strip()):
            p._element.getparent().remove(p._element)
            n += 1
    return n


def main():
    d = docx.Document(DOCX)
    n = insert_figs(d)
    cleaned = clean_placeholders(d)
    set_widths(d)
    cover = break_after_cover(d)
    try:
        page_number(d)
    except Exception as e:
        print("页码设置失败:", e)
    d.save(DOCX)
    print("图片:", n, "｜ 表格:", len(d.tables), "｜ 清理占位:", cleaned, "｜ 封面分页:", cover)


if __name__ == "__main__":
    main()

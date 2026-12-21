# -*- coding: utf-8 -*-
"""把示意图插入由 HTML 转换得到的 docx：按「图 X.X」题注定位，在题注上方插入图片并居中。"""
import os
import docx
from docx.shared import Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

BASE = os.path.dirname(os.path.abspath(__file__))
DOCX = os.path.join(BASE, "医院门诊预约挂号系统-设计文档.docx")

# 题注前缀 -> (图片文件, 宽度cm)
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


def clear_para(p):
    """清空段落里已有的 run（题注可能被转换器塞了别的东西）"""
    for r in list(p.runs):
        r._element.getparent().remove(r._element)


def main():
    d = docx.Document(DOCX)
    inserted = 0
    for p in list(d.paragraphs):
        text = p.text.strip()
        for prefix, rel, width in FIGS:
            if text.startswith(prefix):
                img = os.path.join(BASE, rel.replace("/", os.sep))
                if not os.path.exists(img):
                    print("缺图:", img)
                    continue
                holder = p.insert_paragraph_before()
                holder.alignment = WD_ALIGN_PARAGRAPH.CENTER
                holder.paragraph_format.space_before = Cm(0.3)
                holder.paragraph_format.space_after = Cm(0.1)
                holder.add_run().add_picture(img, width=Cm(width))
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                inserted += 1
                break
    d.save(DOCX)
    print("已插入图片:", inserted)


if __name__ == "__main__":
    main()

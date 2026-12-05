# -*- coding: utf-8 -*-
"""生成汇报给学长的项目文档（docx）。

用法：python make_report.py <输出.docx>
依赖：python-docx（随工作区 Python 提供）。
"""

import sys

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

# ---------------------------------------------------------------- 颜色/字体
NAVY = "1F3864"
BLUE = "2E5496"
GREEN = "1E7B34"
ORANGE = "B45309"
RED = "B00020"
GRAY = "595959"
LIGHT = "EAF1FB"
ZEBRA = "F7F9FC"
BORDER = "BFBFBF"
FONT_CN = "宋体"
FONT_HEAD = "微软雅黑"

TEXT_WIDTH = 16.4  # A4 21cm - 左右边距 2.2*2


def set_run_font(run, name_cn=FONT_CN, size=9, bold=False, color=None):
    run.font.name = "Calibri"
    run.font.size = Pt(size)
    run.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), name_cn)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def shade_cell(cell, color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tc_pr.append(shd)


def set_cell_margins(table, top=40, bottom=40, left=80, right=80):
    tbl_pr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for edge, value in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:w"), str(value))
        el.set(qn("w:type"), "dxa")
        mar.append(el)
    tbl_pr.append(mar)


def set_table_borders(table, color=BORDER, size="4"):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), size)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tbl_pr.append(borders)


def set_col_widths(table, widths):
    table.autofit = False
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    table._tbl.tblPr.append(layout)
    for idx, width in enumerate(widths):
        table.columns[idx].width = Cm(width)
    for row in table.rows:
        for idx, width in enumerate(widths):
            row.cells[idx].width = Cm(width)


def keep_rows_together(table):
    for row in table.rows:
        tr_pr = row._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        tr_pr.append(cant)


def repeat_header(table):
    """跨页时重复表头。"""
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.append(header)


def cell_text(cell, text, bold=False, size=9, color=None, align="left",
              font_cn=FONT_CN, space=1):
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.space_before = Pt(space)
    paragraph.paragraph_format.space_after = Pt(space)
    paragraph.paragraph_format.line_spacing = 1.08
    if align == "center":
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "right":
        paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run(text)
    set_run_font(run, font_cn, size, bold, color)


def add_table(doc, headers, rows, widths, status_col=None, header_size=9,
              body_size=9, zebra=True):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    set_cell_margins(table)

    header = table.rows[0]
    for idx, text in enumerate(headers):
        shade_cell(header.cells[idx], NAVY)
        cell_text(header.cells[idx], text, bold=True, size=header_size,
                  color="FFFFFF", align="center", font_cn=FONT_HEAD)

    for r_idx, row in enumerate(rows):
        cells = table.add_row().cells
        for c_idx, value in enumerate(row):
            if zebra and r_idx % 2 == 1:
                shade_cell(cells[c_idx], ZEBRA)
            color = None
            bold = False
            if status_col is not None and c_idx == status_col:
                if value.startswith("已完成"):
                    color = GREEN
                elif value.startswith("进行中"):
                    color = ORANGE
                elif value.startswith("阻塞"):
                    color = RED
                elif value.startswith("待") or value.startswith("未定"):
                    color = GRAY
                bold = True
            cell_text(cells[c_idx], value, bold=bold, size=body_size,
                      color=color,
                      align="center" if (status_col is not None and c_idx == status_col) else "left")
    set_col_widths(table, widths)
    keep_rows_together(table)
    repeat_header(table)
    return table


def add_caption(doc, text):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(2)
    paragraph.paragraph_format.space_after = Pt(8)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run(text)
    set_run_font(run, FONT_CN, 8.5, False, GRAY)


def add_bullets(doc, items, size=10):
    for item in items:
        paragraph = doc.add_paragraph(style="List Bullet")
        paragraph.paragraph_format.space_before = Pt(1)
        paragraph.paragraph_format.space_after = Pt(1)
        paragraph.paragraph_format.line_spacing = 1.25
        run = paragraph.add_run(item)
        set_run_font(run, FONT_CN, size)


def add_callout(doc, title, lines, fill=LIGHT, accent=BLUE):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table, color=accent, size="6")
    set_cell_margins(table, top=100, bottom=100, left=140, right=140)
    set_col_widths(table, [TEXT_WIDTH])
    cell = table.rows[0].cells[0]
    shade_cell(cell, fill)
    first = cell.paragraphs[0]
    first.paragraph_format.space_after = Pt(4)
    run = first.add_run(title)
    set_run_font(run, FONT_HEAD, 10.5, True, accent)
    for line in lines:
        paragraph = cell.add_paragraph()
        paragraph.paragraph_format.space_before = Pt(1)
        paragraph.paragraph_format.space_after = Pt(1)
        paragraph.paragraph_format.line_spacing = 1.22
        run = paragraph.add_run("• " + line)
        set_run_font(run, FONT_CN, 9.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_progress_table(doc, rows):
    headers = ["工作线", "当前内容", "完成度", "状态"]
    widths = [3.0, 5.6, 4.9, 2.9]
    table = doc.add_table(rows=1, cols=4)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    set_cell_margins(table)
    for idx, text in enumerate(headers):
        shade_cell(table.rows[0].cells[idx], NAVY)
        cell_text(table.rows[0].cells[idx], text, bold=True, color="FFFFFF",
                  align="center", font_cn=FONT_HEAD)

    for r_idx, (name, detail, percent, state) in enumerate(rows):
        cells = table.add_row().cells
        if r_idx % 2 == 1:
            for cell in cells:
                shade_cell(cell, ZEBRA)
        cell_text(cells[0], name, bold=True, size=9.5)
        cell_text(cells[1], detail, size=9)

        progress_cell = cells[2]
        progress_cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        paragraph = progress_cell.paragraphs[0]
        paragraph.paragraph_format.space_before = Pt(1)
        paragraph.paragraph_format.space_after = Pt(1)
        filled = int(round(percent / 10.0))
        run = paragraph.add_run("■" * filled)
        set_run_font(run, FONT_CN, 9.5, True, BLUE)
        run = paragraph.add_run("■" * (10 - filled))
        set_run_font(run, FONT_CN, 9.5, False, "D0D0D0")
        run = paragraph.add_run("  %d%%" % percent)
        set_run_font(run, FONT_CN, 9, True, GRAY)

        if state.startswith("阻塞"):
            color = RED
        elif state == "—":
            color = GRAY
        elif percent >= 100:
            color = GREEN
        else:
            color = ORANGE
        cell_text(cells[3], state, bold=True, size=9, color=color, align="center")
    set_col_widths(table, widths)
    keep_rows_together(table)
    repeat_header(table)


def add_code_block(doc, lines):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table, color="D9D9D9", size="4")
    set_cell_margins(table, top=80, bottom=80, left=120, right=120)
    set_col_widths(table, [TEXT_WIDTH])
    cell = table.rows[0].cells[0]
    shade_cell(cell, "F5F5F5")
    paragraph = cell.paragraphs[0]
    paragraph.paragraph_format.line_spacing = 1.15
    for idx, line in enumerate(lines):
        run = paragraph.add_run(line)
        set_run_font(run, "Consolas", 9, False, "333333")
        if idx != len(lines) - 1:
            run.add_break()
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_page_number_footer(section):
    footer = section.footer
    paragraph = footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("第 ")
    set_run_font(run, FONT_CN, 8, False, GRAY)
    run = paragraph.add_run()
    set_run_font(run, FONT_CN, 8, False, GRAY)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)
    run = paragraph.add_run(" 页")
    set_run_font(run, FONT_CN, 8, False, GRAY)


def add_header_text(section):
    header = section.header
    paragraph = header.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = paragraph.add_run("书包生产记账系统（bagwage）· 项目阶段汇报 · 2026-12-05")
    set_run_font(run, FONT_CN, 8, False, "8C8C8C")
    p_pr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "D9D9D9")
    borders.append(bottom)
    p_pr.append(borders)


def thin_rule(doc, color=NAVY, size=12):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(6)
    paragraph.paragraph_format.space_after = Pt(10)
    p_pr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(size))
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    borders.append(bottom)
    p_pr.append(borders)


def build(output_path):
    doc = Document()

    # 页面
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.left_margin = Cm(2.2)
    section.right_margin = Cm(2.2)
    section.header_distance = Cm(1.1)
    section.footer_distance = Cm(1.0)
    section.different_first_page_header_footer = True
    add_header_text(section)
    add_page_number_footer(section)

    # 正文样式
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(10.5)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT_CN)
    normal.paragraph_format.line_spacing = 1.32
    normal.paragraph_format.space_after = Pt(4)

    for style_name, size, color in (("Heading 1", 15, NAVY),
                                    ("Heading 2", 12, BLUE),
                                    ("Heading 3", 10.5, BLUE)):
        style = doc.styles[style_name]
        style.font.name = FONT_HEAD
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.element.rPr.rFonts.set(qn("w:eastAsia"), FONT_HEAD)
        style.paragraph_format.space_before = Pt(12)
        style.paragraph_format.space_after = Pt(6)
        style.paragraph_format.keep_with_next = True

    # ---------------- 封面
    for _ in range(3):
        doc.add_paragraph()

    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(2)
    run = paragraph.add_run("项 目 阶 段 汇 报")
    set_run_font(run, FONT_HEAD, 11, True, GRAY)

    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(4)
    paragraph.paragraph_format.space_after = Pt(2)
    run = paragraph.add_run("书包生产记账系统（bagwage）")
    set_run_font(run, FONT_HEAD, 26, True, NAVY)

    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_after = Pt(10)
    run = paragraph.add_run("需求完成情况 · MSVC 2015 迁移进度 · 后续计划")
    set_run_font(run, FONT_HEAD, 12, False, BLUE)

    thin_rule(doc)

    info = doc.add_table(rows=4, cols=2)
    info.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(info, color="D9D9D9", size="4")
    set_cell_margins(info, top=50, bottom=50, left=100, right=100)
    set_col_widths(info, [3.4, 13.0])
    info_rows = [
        ("汇 报 人", "（填写姓名）"),
        ("汇报日期", "2026 年 12 月 5 日"),
        ("项目版本", "bagwage v1.0（Qt 5.9.1 / SQLite）"),
        ("代码规模", "50 个源文件、约 6,450 行；6 张表、168 项自检"),
    ]
    for idx, (key, value) in enumerate(info_rows):
        shade_cell(info.rows[idx].cells[0], "F2F5FA")
        cell_text(info.rows[idx].cells[0], key, bold=True, size=9.5, color=NAVY,
                  font_cn=FONT_HEAD)
        cell_text(info.rows[idx].cells[1], value, size=9.5)

    doc.add_paragraph().paragraph_format.space_after = Pt(10)

    add_callout(doc, "一页结论（给学长）", [
        "需求清单里的 6 项功能需求已全部实现，168 项自检在 MinGW 与 MSVC 两条链上均为全绿。",
        "当前交付物：32 位 MinGW 绿色包 dist\\（28 个文件 / 32.7 MB），在只有系统 PATH 的机器上也能独立运行。",
        "MSVC 2015 迁移完成约 45%：Qt 5.9.1 msvc2015_64 + 编译链接已通，卡在 v140 工具集与打包工具。",
        "按当前口径剩余约 1 个工作日；若 32 位是硬性要求，另加约 4 小时。需要学长拍板 2 个交付口径（见第七节）。",
    ])

    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(14)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = paragraph.add_run("报告结构：")
    set_run_font(run, FONT_HEAD, 9.5, True, NAVY)
    run = paragraph.add_run("一、项目概况 ｜ 二、需求完成情况 ｜ 三、当前进度 ｜ 四、验证与证据 ｜ "
                            "五、MSVC 2015 迁移 ｜ 六、排期与里程碑 ｜ 七、待确认事项 ｜ 附录 A–C")
    set_run_font(run, FONT_CN, 9.5, False, GRAY)

    doc.add_page_break()

    # ---------------- 一、项目概况
    doc.add_heading("一、项目概况", level=1)
    doc.add_heading("1.1 背景与目标", level=2)
    paragraph = doc.add_paragraph(
        "工厂按楼层组织工人生产书包，工资按计件结算：完成某道工序的件数 × 该工序的计件单价。"
        "系统把员工、工序、书包、订单、计件明细这些数据管起来，按月自动核算每个员工的工资，"
        "并用柱状图/饼图展示月度生产情况。数据之间存在引用关系（订单引用书包、明细引用员工与工序），"
        "删除被引用的数据必须拦截，避免留下“没人认领”的脏数据。")
    paragraph.paragraph_format.first_line_indent = Cm(0.74)

    doc.add_heading("1.2 技术栈与规模", level=2)
    add_table(doc,
              ["层次", "选型", "说明"],
              [
                  ["界面", "Qt 5.9.1 Widgets", "主窗口 + 对话框；信号槽连接"],
                  ["数据", "SQLite（Qt Sql）", "本地单文件 bagwage.db，使用 Qt 自带 qsqlite 驱动"],
                  ["访问", "QSqlQuery，一张表一个 DAO", "SQL 只出现在 DAO 层，便于替换与审查"],
                  ["构建（现交付）", "qmake + MinGW 5.3（32 位）", "工具链路径由 BAGWAGE_QTDIR / BAGWAGE_MINGW 传入"],
                  ["构建（迁移中）", "qmake + MSVC 2015 版 Qt（x64）", "编译器当前为 VS2022 的 19.44，v140 工具集待装"],
                  ["测试", "内置 --selftest", "临时库运行，168 项断言"],
              ],
              [3.0, 5.0, 8.4])
    add_caption(doc, "表 1  技术栈与工程规模")
    paragraph = doc.add_paragraph(
        "工程共 6 张表 + 6 个索引，50 个源文件约 6,450 行（不含 moc/qrc 等生成文件），"
        "自检覆盖数据层、业务层、界面与线程回归。")
    paragraph.paragraph_format.first_line_indent = Cm(0.74)

    doc.add_heading("1.3 架构分层", level=2)
    add_code_block(doc, [
        "UI 层        mainwindow + 各功能对话框      输入校验、弹窗、刷新表格",
        "        ↓ 调用",
        "Service 层   事务 / 引用校验 / 统计聚合       业务规则的唯一入口",
        "        ↓ 调用",
        "DAO 层       一张表一个 DAO                  SQL 查询",
        "        ↓",
        "SQLite       bagwage.db（本地单文件）",
    ])
    paragraph = doc.add_paragraph(
        "分层规矩：UI 层不直接碰 DAO、不开事务、不做业务计算；SQL 只在 DAO；"
        "事务与引用校验只在 Service。代码审查已确认 UI 层没有 QSqlQuery，也没有 include 任何 DAO 的 SQL 实现。")
    paragraph.paragraph_format.first_line_indent = Cm(0.74)

    # ---------------- 二、需求完成情况
    doc.add_heading("二、需求完成情况", level=1)
    doc.add_heading("2.1 功能需求（对照《需求清单》第四节）", level=2)
    add_table(doc,
              ["需求", "实现要点", "状态"],
              [
                  ["1. 基础数据管理", "员工/工序/书包三套增删改查；删除前 Service 查订单与明细引用，有引用则弹窗拦截", "已完成"],
                  ["2. 书包-工序单价", "新增/编辑书包时在同一事务里整组替换单价表；删掉的单价不会残留", "已完成"],
                  ["3. 订单管理", "订单头 + 多条明细一次写入；按订单分页（DISTINCT order_id 子查询 + 回查主表）；支持按员工筛选", "已完成"],
                  ["4. 计件工资核算", "按月按员工汇总；明细保存时写单价快照；构成按「工序 × 书包 × 单价」聚合，行行满足「小计 = 数量 × 单价」", "已完成"],
                  ["5. 月度统计图表", "柱状图（员工产量）+ 饼图（工序占比）；聚合在 QThread 独立连接执行；空月份只提示、不画图", "已完成"],
                  ["6. 数据一致性", "主表+子表同一事务，任一步失败整体回滚；删除前做引用校验", "已完成"],
              ],
              [3.4, 10.4, 2.6], status_col=2)
    add_caption(doc, "表 2  六项功能需求全部落地")

    doc.add_heading("2.2 工程类要求", level=2)
    add_table(doc,
              ["要求（需求清单）", "落实情况", "状态"],
              [
                  ["技术栈", "Qt Widgets + SQLite + QSqlQuery；一张表一个 DAO", "已完成"],
                  ["业务实体", "5 张表 + 1 张关联表；订单明细含 unit_price 快照字段", "已完成"],
                  ["架构分层", "UI → Service → DAO；UI 层无 SQL、无事务", "已完成"],
                  ["线程注意事项", "子线程自建 QSQLITE 连接，用完 removeDatabase，不共享主连接", "已完成"],
                  ["空数据注意事项", "图表绘制前判空；空月份显示「该月没有计件记录」", "已完成"],
                  ["路径变量化", "build.bat / package.bat / .vscode 统一读两个环境变量", "已完成（MinGW）"],
                  ["迁移注意事项", "ensureSchema 在事务内补列并回填，幂等、可重复执行", "已完成"],
              ],
              [3.4, 9.8, 3.2], status_col=2)
    add_caption(doc, "表 3  技术栈、分层与注意事项落实情况")

    doc.add_heading("2.3 三个关键设计决策", level=2)
    add_bullets(doc, [
        "分页维度：先对明细过滤后取 DISTINCT order_id 并 LIMIT，再回查主表，总数用 COUNT(DISTINCT order_id)。"
        "避免把“一页 10 个订单”变成“10 条明细”。",
        "单价快照（方案 B）：订单明细落库时把当时单价写进 order_detail.unit_price；"
        "工资、订单合计、明细页统一按 COALESCE(快照, 现价) 取价。调价不再改写历史工资。",
        "构成聚合键：工序 × 书包 × 单价（按分取整）。同一工序做过不同书包、或中途调过价时拆成多行，"
        "保证每行都满足「小计 = 数量 × 单价」。",
        "补充口径：process.price（工序通用单价）只作参考展示，不参与任何工资计算，需求文档已注明。",
    ], size=10)

    # ---------------- 三、当前进度
    doc.add_heading("三、当前进度", level=1)
    doc.add_heading("3.1 三条工作线", level=2)
    add_progress_table(doc, [
        ("A. 需求功能", "六项功能 + 168 项自检", 100, "已完成"),
        ("B. MSVC 构建", "Qt kit、/utf-8、编译链接已通", 45, "进行中"),
        ("C. 交付验收", "MinGW 包完成，等 MSVC 包", 60, "进行中"),
        ("整体（加权）", "功能 55% / MSVC 30% / 交付 15%", 78, "—"),
    ])
    add_caption(doc, "表 4  进度总览（■ 为已完成部分）")

    doc.add_heading("3.2 当前位置", level=2)
    paragraph = doc.add_paragraph(
        "A 线（需求功能）已全部完成；B 线完成 B1–B3（Qt kit、源码 /utf-8、qmake+nmake 编译链接），"
        "当前停在第 4 项（clean 后能否复现自检）之前；C 线已完成 MinGW 打包与独立自检，"
        "等 B5/B7 产出 MSVC 包后做总验收。")
    paragraph.paragraph_format.first_line_indent = Cm(0.74)

    doc.add_heading("3.3 已完成清单", level=2)
    add_bullets(doc, [
        "功能：6/6 需求落地；MinGW 与 MSVC 两条链均为 168 PASS / 0 FAIL。",
        "代码：单价快照与迁移回填、工资构成聚合修正、占位页清理、process.price 定性。",
        "构建：MinGW（build.bat/package.bat）与 MSVC（build-msvc.bat）两套脚本；路径全部变量化。",
        "交付：MinGW 绿色包 dist\\ 与 bagwage-1.0-win32.zip 已用新版本重建。",
        "文档：需求清单、修改操作指南、两处 README、开发环境说明已同步。",
        "留证：docs/app-wage-mixed-prices.png（混合单价 3 行）与 app-wage-snapshot-proof.png（调价后不变）。",
    ], size=10)

    # ---------------- 四、验证与证据
    doc.add_heading("四、验证与证据", level=1)
    doc.add_heading("4.1 自检结果", level=2)
    add_table(doc,
              ["链路", "命令 / 条件", "结果"],
              [
                  ["MinGW 32 位", "build.bat test", "168 PASS / 0 FAIL"],
                  ["MSVC x64（19.44）", "build-msvc.bat test（需设 QT_PLUGIN_PATH）", "168 PASS / 0 FAIL"],
                  ["打包版（MinGW）", "dist\\bagwage.exe --selftest（PATH 仅 System32）", "168 PASS / 退出码 0"],
              ],
              [4.2, 8.6, 3.6])
    add_caption(doc, "表 5  两条构建链与打包版的自检结果")

    doc.add_heading("4.2 旧库迁移与调价实测", level=2)
    add_bullets(doc, [
        "用旧版 DDL 造演示库（没有 unit_price 列）：3 个员工、3 道工序、2 款书包、3 个订单、7 条明细。",
        "新程序首次启动：ensureSchema 自动补列，并把 7 条明细回填为当时的现价（0.45 / 0.25 / 1.20 / 0.60）。",
        "把书包 A 的缝纫单价从 0.45 改成 0.90 后重开：工资页数字一个未变，两张截图字节级一致，"
        "证明工资读的是明细快照而不是书包现价。",
    ], size=10)

    doc.add_heading("4.3 交付物状态", level=2)
    add_table(doc,
              ["交付物", "内容", "状态"],
              [
                  ["dist\\", "28 个文件 / 32.7 MB，含 Qt DLL、插件、中文翻译", "已更新"],
                  ["bagwage-1.0-win32.zip", "13.6 MB 绿色包，解压即用", "已更新"],
                  ["dist-msvc\\", "MSVC x64 绿色包（待打包脚本改造）", "待开始"],
                  ["源码 + 文档", "50 个源文件 / 约 6,450 行；4 份说明文档", "已就绪"],
              ],
              [4.6, 9.2, 2.6], status_col=2)
    add_caption(doc, "表 6  交付物清单")

    picture = doc.add_paragraph()
    picture.alignment = WD_ALIGN_PARAGRAPH.CENTER
    picture.paragraph_format.space_before = Pt(6)
    run = picture.add_run()
    run.add_picture("docs/app-wage-mixed-prices.png", width=Cm(15.6))
    add_caption(doc, "图 1  工资构成：同一工序的两款书包拆成两行，每行都满足「小计 = 数量 × 单价」（演示数据）")

    # ---------------- 五、MSVC 2015 迁移
    doc.add_heading("五、MSVC 2015 迁移进度", level=1)
    doc.add_heading("5.1 已完成部分（B1–B3）", level=2)
    add_bullets(doc, [
        "B1 Qt kit：Qt 5.9.1 msvc2015_64（含 QtCharts），qmake spec = win32-msvc。",
        "B2 源码适配：bagwage.pro 增加 msvc { QMAKE_CFLAGS/CXXFLAGS += /utf-8 }，避免中文乱码。",
        "B3 编译与验证：qmake + nmake，0 error / 0 warning，产出 x64 可执行文件（485 KB）；"
        "设 QT_PLUGIN_PATH 后 --selftest 为 168 PASS / 0 FAIL。",
    ], size=10)

    doc.add_heading("5.2 待办与工时", level=2)
    add_table(doc,
              ["编号", "任务", "依赖", "工时", "状态"],
              [
                  ["B4", "clean 后可复现：脚本生成 qt.conf 或设 QT_PLUGIN_PATH", "—", "0.5 h", "待开始"],
                  ["B5", "MSVC 打包：手工部署 Qt DLL/插件/VC 运行库/翻译", "—", "2 h", "待开始"],
                  ["B6", "安装 MSVC v140（VS2015）工具集", "学长/管理员", "0.5–1 h", "阻塞"],
                  ["B7", "切 v140 编译 + 168 自检 + 确认 cl 19.00", "B6", "1 h", "待开始"],
                  ["B8", "可选：32 位 MSVC（补 32 位 QtCharts）", "口径确认", "3–4 h", "未定"],
                  ["B9", ".gitignore 与 README/环境说明的 MSVC 段", "—", "1 h", "待开始"],
                  ["C2", "dist-msvc\\ + zip + 自检", "B5", "0.5 h", "待开始"],
                  ["C3", "总验收：双链 + 打包版 + 截图记录", "B7、C2", "1–2 h", "待开始"],
              ],
              [1.4, 8.6, 3.0, 1.8, 2.2], status_col=4)
    add_caption(doc, "表 7  剩余任务与工时估算")

    doc.add_heading("5.3 卡点与风险", level=2)
    add_table(doc,
              ["风险", "影响", "应对"],
              [
                  ["未安装 v140 工具集", "当前 cl 为 19.44，严格意义上的 MSVC 2015 不成立", "VS Installer 勾选 VC.140；或经确认接受 VS2022 编译器"],
                  ["MSVC kit 缺 windeployqt", "原 package 流程不能直接用", "手工部署 Qt DLL/插件/VC 运行库（B5）"],
                  ["32 位 QtCharts 缺失", "无法产出 32 位 MSVC 包", "补装 32 位 QtCharts 组件或源码编译（B8）"],
                  ["双工具链共用 .qmake.stash", "切换构建时 qmake 可能报错", "build-msvc.bat 启动时删除并重建（已处理）"],
                  ["32/64 位 DLL 混用", "启动失败或 0xC000007B", "dist（MinGW32）与 dist-msvc（x64）严格分目录"],
              ],
              [3.8, 6.4, 6.2])
    add_caption(doc, "表 8  风险与应对")

    doc.add_heading("5.4 三种交付口径的耗时", level=2)
    add_bullets(doc, [
        "口径 1（只要求 MSVC 能编译运行）：当前已基本达到，剩 B4/B5/B9/C2/C3，约 5–6 小时。",
        "口径 2（必须是 MSVC 2015 编译器 + 64 位）：再加 B6（安装）与 B7（验证），约 1 个工作日。",
        "口径 3（必须 32 位 + MSVC 2015）：再加 B8，约 2 个工作日（含 32 位 QtCharts 安装/编译）。",
    ], size=10)

    # ---------------- 六、排期
    doc.add_page_break()
    doc.add_heading("六、后续排期与里程碑", level=1)
    doc.add_heading("6.1 排期（按 1 个工作日）", level=2)
    add_table(doc,
              ["时段", "事项", "负责", "产出"],
              [
                  ["今天剩余时间", "B4、B5、B9、C2", "我", "MSVC 绿色包 + 脚本文档"],
                  ["学长空闲 1 小时", "B6：VS Installer 勾选 v140 工具集", "学长/我", "cl 19.00 可用"],
                  ["明天上午", "B7、C3：v140 编译与总验收", "我", "验收记录与截图"],
              ],
              [3.4, 7.2, 2.6, 3.2])
    add_caption(doc, "表 9  建议排期")

    doc.add_heading("6.2 里程碑", level=2)
    add_table(doc,
              ["里程碑", "验收标准", "预计"],
              [
                  ["M1 MSVC 可复现构建", "clean 后 build-msvc.bat test 168 PASS", "今天"],
                  ["M2 MSVC 可打包", "dist-msvc\\bagwage.exe --selftest 168 PASS", "今天"],
                  ["M3 严格 2015 验证", "cl 版本 19.00 + 168 PASS", "明天"],
                  ["M4 总验收", "双链 + 打包版 + 验收记录", "明天"],
              ],
              [4.4, 9.4, 2.6])
    add_caption(doc, "表 10  里程碑与验收标准")

    # ---------------- 七、请学长确认
    doc.add_heading("七、需要学长确认/支持的事项", level=1)
    add_bullets(doc, [
        "MSVC 2015 编译器是硬性要求，还是“MSVC 能编译运行”即可？这决定要不要装 v140 工具集。",
        "必须 32 位，还是 64 位也可接受？这决定要不要补 32 位 QtCharts（约 +4 小时）。",
        "交付物形式：源码 + 绿色包 + 文档即可，还是需要 Visual Studio 工程（.sln/.vcxproj）？",
        "验收/演示的时间与形式（现场运行、录屏、还是只看文档与截图）？",
        "是否需要在学长的机器上复现？需要的话我把环境变量和一键脚本整理好。",
    ], size=10.5)

    add_callout(doc, "请学长帮忙拍板", [
        "第 1、2 项确认后，剩余工期即可锁定为“半天”或“1 个工作日”；若都不强制，本周即可收尾。",
        "v140 工具集需要管理员权限安装，若我无法操作，需要学长协助在 VS Installer 中勾选。",
    ])

    # ---------------- 附录
    doc.add_page_break()
    doc.add_heading("附录 A  关键文件索引", level=1)
    add_table(doc,
              ["文件", "作用"],
              [
                  ["bagwage.pro", "qmake 工程；含 msvc:/utf-8 与 Qt 模块声明"],
                  ["build.bat / package.bat", "MinGW 构建与打包（现交付链路）"],
                  ["build-msvc.bat", "MSVC 构建与打包（迁移中）"],
                  ["dao/models.h", "实体结构体与 unit_price 快照字段"],
                  ["service/orderservice.cpp", "订单事务、明细写入与快照落库"],
                  ["service/wageservice.cpp", "工资汇总与「工序×书包×单价」构成聚合"],
                  ["db/dbmanager.cpp", "建表、索引、轻量迁移与快照回填"],
                  ["selftest.cpp", "168 项自检（数据、业务、界面、线程）"],
                  ["docs/app-wage-mixed-prices.png", "工资构成界面截图（图 1）"],
              ],
              [5.2, 11.2])
    add_caption(doc, "表 A1  关键文件")

    doc.add_heading("附录 B  构建与自检命令", level=1)
    add_code_block(doc, [
        "cd bagwage",
        "",
        "build.bat test            :: MinGW：编译 + 168 项自检",
        "build.bat run             :: MinGW：启动界面",
        "package.bat               :: MinGW：生成绿色包 dist\\",
        "",
        "build-msvc.bat test       :: MSVC：需先设 QT_PLUGIN_PATH（B4 待修）",
        "build-msvc.bat package    :: MSVC：打包（B5 待改）",
    ])

    doc.add_heading("附录 C  相关文档", level=1)
    add_table(doc,
              ["文档", "内容"],
              [
                  ["需求清单.md", "需求、实体、口径与注意事项"],
                  ["修改操作指南.md", "每项问题的改法、实施记录与验证结果"],
                  ["bagwage/README.md", "设计说明、踩坑记录、打包流程"],
                  ["开发环境说明.md", "工具链、VS Code 配置与构建方式"],
              ],
              [4.6, 11.8])
    add_caption(doc, "表 C1  文档索引")

    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(18)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run("本报告数据截止 2026-12-05 16:30；后续进展会同步更新。")
    set_run_font(run, FONT_CN, 8.5, False, GRAY)

    doc.core_properties.title = "书包生产记账系统（bagwage）项目阶段汇报"
    doc.core_properties.subject = "需求完成情况、MSVC 2015 迁移进度与后续计划"
    doc.core_properties.author = "项目汇报"
    doc.save(output_path)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("usage: python make_report.py <out.docx>")
    build(sys.argv[1])
    print("saved", sys.argv[1])

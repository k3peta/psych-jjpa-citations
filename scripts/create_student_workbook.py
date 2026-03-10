#!/usr/bin/env python3
"""Create the student-facing Excel workbook for unordered reference entry."""

from __future__ import annotations

from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation


HEADERS = [
    "language",
    "entry_type",
    "authors",
    "authors_sort",
    "year",
    "title",
    "container_title",
    "volume",
    "issue",
    "pages",
    "publisher",
    "editors",
    "editors_sort",
    "place",
    "doi",
    "url",
]

SAMPLE_ROWS = [
    ["en", "book", "Garcia, Elena P.", "garcia elena", "2019", "Foundations of Reflective Learning", "", "", "", "", "North River Press", "", "", "", "", ""],
    ["ja", "article-journal", "佐藤 真理", "sato mari", "2021", "学習方略の自己調整に関する基礎的検討", "教育心理学研究", "69", "2", "145-156", "", "", "", "", "10.1234/jser.69.145", ""],
    ["en", "webpage", "Wilson, Peter J.", "wilson peter", "2016", "Research note archive", "Open Methods Archive", "", "", "", "Open Methods Archive", "", "", "", "", "https://example.org/archive"],
    ["ja", "chapter", "上田 智子", "ueda tomoko", "2017", "批判的思考を促す授業デザイン", "大学教育の新展開", "", "", "88-102", "北星堂", "中村 恒一|森田 直子", "nakamura koichi|morita naoko", "", "", ""],
    ["en", "article-journal", "Brown, Lisa M.", "brown lisa", "2018", "Decision framing and peer feedback", "Journal of Learning Sciences", "27", "3", "201-220", "", "", "", "", "10.5555/jls.27.201", ""],
    ["ja", "report", "小山 直人", "koyama naoto", "2023", "高等教育における学習支援の実態調査", "", "", "", "", "東都教育研究所", "", "", "", "", "https://example.jp/report2023"],
    ["en", "article-journal", "Anderson, Mark T.|Lee, Hannah Q.", "anderson mark|lee hannah", "2020", "Metacognitive prompts in collaborative settings", "Instructional Inquiry", "14", "1", "33-49", "", "", "", "", "10.7777/ii.14.33", ""],
    ["ja", "article-journal", "伊藤 健太|青木 彩", "ito kenta|aoki aya", "2020", "協同学習場面における相互評価の効果", "心理学研究", "91", "1", "25-36", "", "", "", "", "10.4992/jjpsy.91.25", ""],
    ["en", "thesis", "Clark, Nina R.", "clark nina", "2022", "Attention shifts during online seminars", "", "", "", "", "East Bay University", "", "", "", "", "https://example.edu/thesis/clark2022"],
    ["ja", "article-journal", "佐藤 真理", "sato mari", "2021", "学習方略指導が振り返り記述に与える影響", "教育心理学研究", "69", "4", "301-313", "", "", "", "", "10.1234/jser.69.301", ""],
]

COLUMN_WIDTHS = {
    "A": 11, "B": 18, "C": 28, "D": 28, "E": 10, "F": 36, "G": 28, "H": 9,
    "I": 9, "J": 12, "K": 20, "L": 28, "M": 28, "N": 12, "O": 26, "P": 32,
}


def build_workbook() -> Workbook:
    wb = Workbook()
    ws = wb.active
    ws.title = "入力シート"

    header_fill = PatternFill(fill_type="solid", fgColor="D9EAF7")
    note_fill = PatternFill(fill_type="solid", fgColor="FFF2CC")

    ws.freeze_panes = "A2"
    ws.append(HEADERS)
    for row in SAMPLE_ROWS:
        ws.append(row)

    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for column, width in COLUMN_WIDTHS.items():
        ws.column_dimensions[column].width = width

    for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=len(HEADERS)):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)

    language_validation = DataValidation(type="list", formula1='"ja,en"', allow_blank=False)
    entry_validation = DataValidation(
        type="list",
        formula1='"article-journal,book,chapter,report,webpage,thesis"',
        allow_blank=False,
    )
    ws.add_data_validation(language_validation)
    ws.add_data_validation(entry_validation)
    language_validation.add(f"A2:A200")
    entry_validation.add(f"B2:B200")

    rules = wb.create_sheet("記入ルール")
    rules["A1"] = "学生用入力ルール"
    rules["A1"].font = Font(bold=True, size=14)
    rules["A3"] = "1. 行の並べ替えは不要です。入力順のまま提出してください。"
    rules["A4"] = "2. 1行に1文献を入力します。"
    rules["A5"] = "3. 日本語著者は authors に「姓 名」、authors_sort にアルファベット読みを入れます。"
    rules["A6"] = '4. 外国語著者は authors に "Family, Given Middle" を | 区切りで入れます。'
    rules["A7"] = "5. DOI があれば doi を優先し、URL は DOI がないときだけ入れます。"
    rules["A8"] = "6. 完成後は Excel から「CSV UTF-8 (コンマ区切り)」で保存します。"
    rules["A10"] = "列の意味"
    rules["A10"].font = Font(bold=True)
    rules["A11"] = "language: ja または en"
    rules["A12"] = "entry_type: article-journal / book / chapter / report / webpage / thesis"
    rules["A13"] = "authors: 著者一覧。複数は | 区切り"
    rules["A14"] = "authors_sort: 日本語著者のアルファベット読み。複数は | 区切り"
    rules["A15"] = "container_title: 雑誌名、書名、サイト名"
    rules["A16"] = "editors / editors_sort: 編書中の章で使用"
    rules["A18"] = "このサンプルには未ソートのダミー文献10件が入っています。"
    rules["A18"].fill = note_fill
    rules.column_dimensions["A"].width = 88

    return wb


def main() -> int:
    output_path = Path(__file__).resolve().parent.parent / "assets" / "reference_input_sheet.xlsx"
    wb = build_workbook()
    wb.save(output_path)
    print(f"Wrote workbook to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

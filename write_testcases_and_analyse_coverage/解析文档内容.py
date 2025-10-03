import pandas as pd
from docx import Document
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from pathlib import Path
import re
import os


class RequirementExtractor:
    def __init__(self, file_path):
        self.file_path = Path(file_path)
        self.requirements = []
        self.output_dir = Path.cwd() / "output"
        self.output_dir.mkdir(exist_ok=True)

    def analyze_document_deep(self):
        """深度分析文档结构"""
        print(f"🔍 深度分析文档: {self.file_path.name}")

        try:
            doc = Document(self.file_path)
            print(f"📊 文档共 {len(doc.paragraphs)} 个段落, {len(doc.tables)} 个表格")

            print("\n" + "=" * 100)
            print("📋 文档详细内容分析")
            print("=" * 100)

            # 分析所有段落
            print("\n📝 段落内容分析:")
            print("-" * 50)
            for i, paragraph in enumerate(doc.paragraphs):
                text = paragraph.text.strip()
                if text and len(text) > 2:
                    style = paragraph.style.name if paragraph.style else "无样式"
                    print(f"段落 {i + 1:3d} [{style:15}]：{text}")

            # 分析所有表格
            print("\n\n📊 表格详细分析:")
            print("-" * 50)
            for table_idx, table in enumerate(doc.tables):
                print(f"\n表格 {table_idx + 1}: {len(table.rows)}行 × {len(table.rows[0].cells)}列")

                for row_idx, row in enumerate(table.rows):
                    row_data = []
                    for cell_idx, cell in enumerate(row.cells):
                        cell_text = cell.text.strip()
                        if cell_text:
                            row_data.append(f"列{cell_idx + 1}: '{cell_text}'")

                    if row_data:
                        row_type = "表头" if row_idx == 0 else f"数据行{row_idx}"
                        print(f"  {row_type}: {', '.join(row_data)}")

            # 查找可能的需求内容
            print("\n\n🔎 可能的需求内容:")
            print("-" * 50)
            requirement_keywords = ['should', 'must', '需要', '要求', '功能', '支持', '提供', '实现']

            for i, paragraph in enumerate(doc.paragraphs):
                text = paragraph.text.strip()
                if text and any(keyword in text.lower() for keyword in requirement_keywords):
                    print(f"📍 段落 {i + 1}: {text}")

            # 分析表格中的需求内容
            print("\n\n🔎 表格中的需求内容:")
            print("-" * 50)
            for table_idx, table in enumerate(doc.tables):
                if len(table.rows) > 1 and len(table.rows[0].cells) >= 2:
                    print(f"\n表格 {table_idx + 1} 的可能需求:")
                    for row_idx in range(1, min(5, len(table.rows))):  # 只看前4行数据
                        row = table.rows[row_idx]
                        if len(row.cells) >= 2:
                            col1 = row.cells[0].text.strip()
                            col2 = row.cells[1].text.strip()
                            if col1 and col2:
                                print(f"  行 {row_idx + 1}: '{col1}' → '{col2[:50]}...'")

            return True

        except Exception as e:
            print(f"❌ 文档分析错误: {e}")
            return False

    def extract_with_debug(self):
        """带调试信息的提取"""
        print(f"🚀 开始带调试提取: {self.file_path.name}")

        try:
            doc = Document(self.file_path)

            # 重置需求列表
            self.requirements = []

            print("\n" + "=" * 100)
            print("🔍 提取过程跟踪")
            print("=" * 100)

            current_section = ""
            current_subsection = ""
            section_found = False

            for i, paragraph in enumerate(doc.paragraphs):
                text = paragraph.text.strip()
                if not text:
                    continue

                # 检测标题
                is_title = False
                title_type = ""

                # 检查各种标题模式
                if re.match(r'^(\d+)\.\s+.+', text):
                    is_title = True
                    title_type = "一级标题"
                    current_section = text
                    current_subsection = ""
                    section_found = True
                    print(f"\n🎯 发现{title_type}: {current_section}")

                elif re.match(r'^(\d+\.\d+)\.\s+.+', text) or re.match(r'^(\d+\.\d+)\s+.+', text):
                    is_title = True
                    title_type = "二级标题"
                    current_subsection = text
                    if section_found:
                        print(f"   📋 发现{title_type}: {current_subsection}")

                elif re.match(r'^[A-Z][A-Za-z\s]{10,}$', text):
                    is_title = True
                    title_type = "大写标题"
                    if not section_found:
                        current_section = text
                        section_found = True
                        print(f"\n🎯 发现{title_type}: {current_section}")

                # 处理需求内容（非标题文本）
                if not is_title and section_found:
                    # 检查是否是需求内容
                    if self._is_requirement_text(text):
                        requirement = {
                            '序号': len(self.requirements) + 1,
                            '主章节': current_section,
                            '子章节': current_subsection,
                            '需求内容': text,
                            '位置': f"段落{i + 1}",
                            '类型': '文本需求'
                        }
                        self.requirements.append(requirement)
                        print(f"   ✅ 提取文本需求: {text[:60]}...")

            # 处理表格
            print(f"\n📊 开始处理表格...")
            for table_idx, table in enumerate(doc.tables):
                if section_found and len(table.rows) >= 2:
                    table_requirements = self._extract_table_requirements(table, table_idx + 1, current_section,
                                                                          current_subsection)
                    if table_requirements:
                        print(f"   📋 表格{table_idx + 1}: 提取到 {len(table_requirements)} 个需求")

            print(f"\n📊 提取结果: 共 {len(self.requirements)} 个需求")

            if self.requirements:
                self.export_to_excel()

            return True

        except Exception as e:
            print(f"❌ 提取错误: {e}")
            return False

    def _is_requirement_text(self, text):
        """判断是否是需求文本"""
        if len(text) < 10:
            return False

        requirement_indicators = [
            'should', 'must', 'shall', 'need to', 'require',
            '需要', '要求', '必须', '应该', '应当',
            '支持', '提供', '实现', '允许', '确保', '保证',
            '功能', '特性', 'feature', 'capability'
        ]

        text_lower = text.lower()
        return any(indicator in text_lower for indicator in requirement_indicators)

    def _extract_table_requirements(self, table, table_num, section, subsection):
        """从表格提取需求"""
        requirements = []

        if len(table.rows) < 2 or len(table.rows[0].cells) < 2:
            return requirements

        # 检查表头
        headers = [cell.text.strip().lower() for cell in table.rows[0].cells]
        print(f"      表头: {headers}")

        # 查找需求列（第二列通常是Detail）
        detail_col_index = 1  # 默认第二列

        for row_idx in range(1, len(table.rows)):
            row = table.rows[row_idx]
            if len(row.cells) > detail_col_index:
                title = row.cells[0].text.strip() if len(row.cells) > 0 else ""
                detail = row.cells[detail_col_index].text.strip()

                if detail and len(detail) > 5:
                    requirement = {
                        '序号': len(self.requirements) + len(requirements) + 1,
                        '主章节': section,
                        '子章节': subsection,
                        '需求标题': title,
                        '需求内容': detail,
                        '位置': f"表格{table_num}行{row_idx + 1}",
                        '类型': '表格需求'
                    }
                    requirements.append(requirement)
                    print(f"       ✅ 表格需求: {title} - {detail[:40]}...")

        self.requirements.extend(requirements)
        return requirements

    def export_to_excel(self):
        """导出到Excel"""
        try:
            wb = Workbook()
            ws = wb.active
            ws.title = "需求清单"

            headers = ['序号', '主章节', '子章节', '需求标题', '需求内容', '位置', '类型']
            for col_num, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col_num, value=header)
                cell.font = Font(bold=True, color="FFFFFF", size=12)
                cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
                cell.alignment = Alignment(horizontal='center', vertical='center')

            column_widths = [8, 25, 25, 30, 60, 20, 15]
            for col_num, width in enumerate(column_widths, 1):
                ws.column_dimensions[get_column_letter(col_num)].width = width

            for row_idx, req in enumerate(self.requirements, 2):
                ws.cell(row=row_idx, column=1, value=req['序号'])
                ws.cell(row=row_idx, column=2, value=req.get('主章节', ''))
                ws.cell(row=row_idx, column=3, value=req.get('子章节', ''))
                ws.cell(row=row_idx, column=4, value=req.get('需求标题', ''))
                content_cell = ws.cell(row=row_idx, column=5, value=req['需求内容'])
                content_cell.alignment = Alignment(wrap_text=True, vertical='top')
                ws.cell(row=row_idx, column=6, value=req['位置'])
                ws.cell(row=row_idx, column=7, value=req['类型'])

            # 添加边框
            thin_border = Border(left=Side(style='thin'), right=Side(style='thin'),
                                 top=Side(style='thin'), bottom=Side(style='thin'))
            for row in range(1, len(self.requirements) + 2):
                for col in range(1, len(headers) + 1):
                    ws.cell(row=row, column=col).border = thin_border

            ws.freeze_panes = "A2"

            output_file = self.output_dir / f"{self.file_path.stem}_需求提取.xlsx"
            wb.save(output_file)

            print(f"💾 已保存Excel文件: {output_file}")
            return output_file

        except Exception as e:
            print(f"❌ 导出Excel失败: {e}")
            return False




def analyze_document_main(original_file):
    """主函数"""
    # 固定文件路径
    file_path = original_file
    print("=" * 100)
    print("🎯 Word文档需求提取调试工具")
    print("=" * 100)
    print(f"📁 文件: {file_path}")
    print("=" * 100)

    try:
        # 创建提取器实例
        extractor = RequirementExtractor(file_path)

        # 第一步：深度分析文档结构
        print("1. 🔍 正在深度分析文档结构...")
        extractor.analyze_document_deep()

        print("\n" + "=" * 100)
        print("2. 🚀 开始提取需求...")
        print("=" * 100)

        # 第二步：提取需求
        extractor.extract_with_debug()

        print("\n" + "=" * 100)
        print("✅ 处理完成！")
        print("=" * 100)

        outfile_path = extractor.export_to_excel()
        return outfile_path

    except Exception as e:
        print(f"❌ 程序执行错误: {e}")



# if __name__ == "__main__":
#     # 安装所需库: pip install python-docx pandas openpyxl
#     main()
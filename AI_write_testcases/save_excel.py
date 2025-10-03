from openpyxl import Workbook
from openpyxl.styles import Font, Alignment


def parse_and_write_to_excel(lt_result):
    # 原始文本数据（以|分隔）
    text_data = lt_result

    # 创建Excel工作簿
    wb = Workbook()
    ws = wb.active
    ws.title = "测试用例"

    # 处理文本数据
    lines = [line.strip() for line in text_data.split('\n') if line.strip()]

    for row_num, line in enumerate(lines, 1):
        # 分割每一行，去除空值和首尾空格
        cells = [cell.strip() for cell in line.split('|') if cell.strip()]

        # 写入Excel
        for col_num, cell_value in enumerate(cells, 1):
            # 替换<br>为换行符
            cell_value = cell_value.replace("<br>", "\n")
            ws.cell(row=row_num, column=col_num, value=cell_value)

            # 设置表头加粗
            if row_num == 1:
                ws.cell(row=row_num, column=col_num).font = Font(bold=True)

            # 设置自动换行
            ws.cell(row=row_num, column=col_num).alignment = Alignment(wrap_text=True)

    # 调整列宽
    for col in ['A', 'B', 'C', 'D']:
        ws.column_dimensions[col].width = 30

    # 保存文件
    wb.save("测试用例.xlsx")
    print("数据已成功写入Excel文件: 测试用例.xlsx")

# 执行函数

# parse_and_write_to_excel(lt_result)

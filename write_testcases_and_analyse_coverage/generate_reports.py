import pandas as pd
from script_testcases import generate_test_cases
from analyse_coverage import validate_with_qwen

def generate_reports(requirements,test_cases):
    """生成完整的测试报告"""
    try:
        # 1. 生成所有数据（不接收返回值）
        test_cases_result = generate_test_cases(requirements,test_cases)
        coverage_df = validate_with_qwen(requirements,test_cases_result)

        # 2. 准备DataFrame
        test_case_df = pd.DataFrame(test_cases_result)

        # 3. 写入Excel
        excel_path = "测试用例及覆盖报告.xlsx"
        with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
            test_case_df.to_excel(
                writer,
                sheet_name="测试用例",
                index=False,
                columns=["id", "name", "steps", "expected", "priority", "requirement_id", "source"]
            )

            if isinstance(coverage_df, pd.DataFrame):
                coverage_df.to_excel(
                    writer,
                    sheet_name="覆盖分析",
                    index=False
                )

        print(f"报告已成功生成: {excel_path}")
        return True

    except Exception as e:
        print(f"生成报告失败: {str(e)}")
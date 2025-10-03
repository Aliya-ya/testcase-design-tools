from dotenv import load_dotenv

from generate_reports import generate_reports
import pandas as pd

from write_testcases_and_analyse_coverage.解析文档内容 import analyze_document_main

load_dotenv()


def process_excel(excel_path):
    """处理Excel文件并提取测试用例数据"""
    try:
        # 读取Excel，header=None保留原始数据，skiprows=1跳过首行
        df = pd.read_excel(excel_path, header=None, skiprows=1, keep_default_na=False)

        results = []
        for _, row in df.iterrows():
            # 检查第一列和第五列是否都有内容
            if not row[0] or not row[4]:
                break  # 任一列为空则停止

            req_id = str(row[0]).strip()
            description = str(row[4]).strip()
            results.append((req_id, description))
        print("results",results)
        return results

    except Exception as e:
        print(f"处理Excel时出错: {str(e)}")
        return []

def process_results(results):
    """处理结果列表并返回所有需求"""
    all_requirements = []
    for req_id, description in results:
        requirements = add_requirement(req_id, description)
        all_requirements.extend(requirements)
    return all_requirements

def add_requirement(results):
    """添加测试需求"""
    requirements = []
    test_cases = []
    for req_id, description in results:
        requirements.append({
            "id": req_id,
            "description": description,
            "coverage": {
                "deepseek": False,
                "qwen": False
            },
            "missing_scenarios": []
        })
    # 生成报告
    print("test_cases:",test_cases)
    print("requirements:", requirements)
    generate_reports(requirements, test_cases)



if __name__ == "__main__":
    original_file = r"/write_testcases_and_analyse_coverage/VC 1.3 URL Import Process.docx"  # 替换为实际文件路径
    output_file = analyze_document_main(original_file)
    result_requirements_point = process_excel(output_file)
    add_requirement(result_requirements_point)

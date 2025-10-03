import json
import os

import pandas as pd
from openai import OpenAI


def validate_with_qwen(requirements,test_cases):
    """使用Qwen验证覆盖度"""
    coverage_data = []

    for req in requirements:
        existing_cases = [tc for tc in test_cases if tc["requirement_id"] == req["id"]]
        if not existing_cases:
            continue

        prompt = f"""评估以下测试用例是否达到需求覆盖度100%：
        需求ID: {req['id']}
        需求描述: {req['description']}

        现有测试用例:
        {json.dumps(existing_cases, indent=2, ensure_ascii=False)}

        请用JSON格式回答：
        {{
            "is_adequately_covered": bool,
            "missing_scenarios": ["未覆盖场景1", "场景2"]
        }}"""

        try:
            client = OpenAI(
                api_key=os.getenv('QWEN_API_KEY'),
                base_url=os.getenv('QWEN_API_URL')
            )
            res_qwen = client.chat.completions.create(
                model="free:Qwen3-30B-A3B",
                messages=[{"role": "user", "content": prompt}],
                stream=False
            )
            print("qwen用例覆盖分析结果：", res_qwen.choices[0].message.content)
            res_qwen_valid = res_qwen.choices[0].message.content
        except Exception as e:
            print(f"Qwen API调用失败: {str(e)}")
            return ""
        if res_qwen_valid:
            try:
                result_qwen = json.loads(res_qwen_valid.split('</think>')[-1].strip())
                print("用例覆盖分析提取结果：", result_qwen)
                req["coverage"]["qwen"] = result_qwen.get("is_adequately_covered", False)
                req["missing_scenarios"] = result_qwen.get("missing_scenarios", [])
                coverage_data.append({
                    "需求ID": req["id"],
                    "需求描述": req["description"],
                    "测试用例数量": sum(1 for tc in test_cases if tc["requirement_id"] == req["id"]),
                    "Qwen验证结果": "通过" if req["coverage"]["qwen"] else "未通过",
                    "缺失场景": "\n".join(req["missing_scenarios"]),
                    "Deepseek生成": "是" if req["coverage"]["deepseek"] else "否"
                })
                return pd.DataFrame(coverage_data)

            except json.JSONDecodeError as e:
                print(f"解析Qwen响应失败: {str(e)}")
                print("响应内容:", res_qwen_valid)
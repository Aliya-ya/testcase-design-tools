import os
import json

import requests


def generate_test_cases(requirements,test_cases):
    """生成测试用例"""
    for req in requirements:
        prompt = f"""作为资深测试工程师，请为以下需求生成测试用例，要求：用例覆盖度100%，越详细越好，考虑‌等价类划分法、边界值分析法、‌错误推测法、判定表法和正交试验法‌等（JSON格式）：
        需求ID: {req['id']}
        需求描述: {req['description']}

        返回格式示例：
        {{
            "test_cases": [
                {{
                    "id": "TC-001",
                    "name": "测试用例名称",
                    "steps": ["步骤1", "步骤2"],
                    "expected": "预期结果",
                    "priority": "高/中/低",
                    "requirement_id": "{req['id']}"
                }}
            ]
        }}"""

        try:
            headers = {
                "Authorization": f"Bearer {os.getenv('DEEPSEEK_API_KEY')}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": "deepseek-r1-250120",
                "messages": [{"role": "user", "content": prompt}]
            }

            res_deepseek = requests.post(
                url=os.getenv('DEEPSEEK_API_URL'),
                headers=headers,
                json=payload,
                timeout=(30, 120)
            )
            # 先检查响应内容类型
            if 'application/json' not in res_deepseek.headers.get('Content-Type', ''):
                print(f"⚠️ 非JSON响应: {res_deepseek.text[:200]}...")  # 打印前200字符
                return ""

            res_deepseek.raise_for_status()
            res_test_cases = res_deepseek.json()["choices"][0]["message"]["content"]
            if res_test_cases:
                try:
                    # 提取JSON部分
                    json_str = res_test_cases.strip().split('```json')[1].split('```')[0].strip()
                    # 解析JSON

                    data = json.loads(json_str)

                    # 获取test_cases
                    cases = data["test_cases"]

                    # 打印test_cases
                    for case in cases:
                        case["source"] = "deepseek"
                    test_cases.extend(cases)
                    req["coverage"]["deepseek"] = len(cases) > 0
                    print("deepseek执行测试用例结果：", test_cases)
                    return test_cases
                except json.JSONDecodeError as e:
                    print(f"JSON解析失败: {str(e)}")
                    print("响应内容:", res_test_cases)

        except requests.exceptions.Timeout:
            print("请求超时，建议检查网络或增加超时时间")
        except Exception as e:
            print(f"API调用失败: {type(e).__name__}: {str(e)}")
        return ""




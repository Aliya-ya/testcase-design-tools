import requests

from save_excel import parse_and_write_to_excel


def deepseek_api_call():
    # API端点配置
    api_url = "https://ark.cn-beijing.volces.com/api/v3/chat/completions"
    api_key = "51d64f71-0354-46ad-bd7e-22f1e0eb8365"  # 生产环境应使用环境变量存储

    # 请求头配置
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}"
    }

    # 请求体数据
    payload = {
        "model": "deepseek-r1-250120",
        "messages": [
            {"role": "user", "content": '''

            [角色] 软件测试专家
            [任务] 运用软件用例设计经验设计需求用例
            [要求] 输出格式为excel表格包含列：用例编号，用例标题，测试步骤，验证结果，用例等级，正反例，同一类用例一条,步骤和期望结果按点换行；
                  用例覆盖度100%，越详细越好，考虑‌等价类划分法、边界值分析法、‌错误推测法、判定表法和正交试验法‌等
            [补充] 需求：Title输入框验证：
                      ○ 未填写该字段的时：This field is required
                      ○ 允许输入字符长度(1-255 characters)
                      ○ 超过255的错误提示：Title validation failure message: "Title must be <255 characters"
                      ○ 允许输入字符类型：不作特别限制'''}
        ]
    }

    try:
        # 发送POST请求
        response = requests.post(
            url=api_url,
            headers=headers,
            json=payload,  # 自动处理JSON序列化
            timeout=100  # 设置超时时间
        )

        # 检查HTTP状态码
        response.raise_for_status()

        # 解析JSON响应
        result = response.json()
        print(result)

        # 提取有效内容
        if result.get('choices'):
            last_result = result['choices'][0]['message']['content']
            return last_result
        else:
            print("响应中缺少有效数据")
            return None

    except requests.exceptions.RequestException as e:
        # 处理网络请求异常
        print(f"请求失败: {str(e)}")
        if hasattr(e, 'response') and e.response:
            print(f"错误详情: {e.response.text}")
        return None
    except ValueError as ve:
        # 处理JSON解析错误
        print(f"响应解析失败: {str(ve)}")
        return None


if __name__ == '__main__':
    print(deepseek_api_call())
    lt_result = deepseek_api_call()
    parse_and_write_to_excel(lt_result)

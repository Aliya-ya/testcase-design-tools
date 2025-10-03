import sys
import itertools


def simple_pict(model_file):
    """简化的 PICT 实现"""

    # 读取和解析模型文件
    parameters = {}
    with open(model_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and ':' in line:
                key, values = line.split(':', 1)
                key = key.strip()
                values = [v.strip() for v in values.split(',')]
                parameters[key] = values

    # 生成表头
    headers = list(parameters.keys())
    print("\t".join(headers))

    # 简单的 pairwise 生成逻辑
    keys = list(parameters.keys())

    # 为每对参数生成组合
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            key1, key2 = keys[i], keys[j]

            for val1 in parameters[key1]:
                for val2 in parameters[key2]:
                    # 创建测试用例
                    test_case = {}
                    test_case[key1] = val1
                    test_case[key2] = val2

                    # 为其他参数设置默认值
                    for key in keys:
                        if key not in test_case:
                            test_case[key] = parameters[key][0]

                    # 输出
                    row = [str(test_case[key]) for key in headers]
                    print("\t".join(row))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("用法: python pict.py model.txt")
        sys.exit(1)

    simple_pict(sys.argv[1])

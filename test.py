# -*- coding: UTF-8 -*-
import sys
import os

# 添加 api 目录到路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'api'))

from index import list_split, getdata

print("测试 list_split 函数...")
# 测试 list_split 函数
test_items = [1, 2, 3, 4, 5, 6, 7, 8, 9]
test_n = 3
result = list_split(test_items, test_n)
print(f"输入: {test_items}, n={test_n}")
print(f"输出: {result}")
print(f"测试通过: {result == [[1, 2, 3], [4, 5, 6], [7, 8, 9]]}")
print()

print("测试 getdata 函数...")
# 测试 getdata 函数
# 注意：这会实际调用 GitHub API，可能会受到 rate limiting 的影响
try:
    result = getdata('Barry-Flynn')
    print(f"总贡献数: {result['total']}")
    print(f"贡献数据组数: {len(result['contributions'])}")
    if result['contributions']:
        print(f"第一组数据: {result['contributions'][0]}")
    print("测试通过: True")
except Exception as e:
    print(f"测试失败: {str(e)}")
print()

print("测试完成!")

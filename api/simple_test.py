# -*- coding: UTF-8 -*-
from index import list_split

# 测试 list_split 函数
def test_list_split():
    print("测试 list_split 函数...")
    test_cases = [
        ([1, 2, 3, 4, 5, 6, 7, 8, 9], 3, [[1, 2, 3], [4, 5, 6], [7, 8, 9]]),
        ([1, 2, 3, 4, 5, 6, 7, 8], 3, [[1, 2, 3], [4, 5, 6], [7, 8]]),
        ([], 3, []),
        ([1, 2, 3], 5, [[1, 2, 3]]),
    ]
    
    for items, n, expected in test_cases:
        result = list_split(items, n)
        print(f"输入: {items}, n={n}")
        print(f"输出: {result}")
        print(f"期望: {expected}")
        print(f"测试通过: {result == expected}")
        print()

if __name__ == "__main__":
    test_list_split()

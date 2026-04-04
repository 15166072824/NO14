#!/usr/bin/env python3
# -*- coding: UTF-8 -*-

# 导入getdata函数
import sys
import os

# 添加当前目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from api.index import getdata

def test_getdata():
    """测试getdata函数的稳定性和可靠性"""
    test_cases = [
        "octocat",  # 有效的GitHub用户名
        "this-is-a-non-existent-user-123456",  # 无效的GitHub用户名
        "",  # 空字符串
        "123",  # 数字
        "test_user_1234567890",  # 长用户名
    ]
    
    for test_user in test_cases:
        print(f"测试用户: {test_user}")
        try:
            result = getdata(test_user)
            print(f"结果: {result}")
            print(f"总贡献数: {result.get('total', 0)}")
            print(f"贡献数据长度: {len(result.get('contributions', []))}")
        except Exception as e:
            print(f"异常: {str(e)}")
        print("-" * 50)

if __name__ == "__main__":
    test_getdata()

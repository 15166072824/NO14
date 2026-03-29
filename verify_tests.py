# -*- coding: UTF-8 -*-
import sys
import os

print("当前工作目录:", os.getcwd())
print("Python 路径:", sys.path[:3])

# 尝试导入模块
try:
    from api.index import list_split, getdata, handler
    print("✓ 成功导入 index.py 模块")
    
    # 测试 list_split 函数
    test_items = [1, 2, 3, 4, 5, 6, 7]
    result = list_split(test_items, 3)
    expected = [[1, 2, 3], [4, 5, 6], [7]]
    if result == expected:
        print("✓ list_split 函数测试通过")
    else:
        print("✗ list_split 函数测试失败")
        print("  预期:", expected)
        print("  实际:", result)
        
except Exception as e:
    print("✗ 导入模块失败:", e)
    import traceback
    traceback.print_exc()

print("\n" + "="*50)
print("测试代码验证完成！")
print("="*50)

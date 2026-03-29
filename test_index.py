# -*- coding: UTF-8 -*-
"""
GitHub用户贡献信息API测试套件
测试类型：
1. 白盒测试：测试核心函数逻辑
2. 黑盒测试：测试HTTP接口服务
"""
import unittest
import json
import sys
from unittest.mock import patch, MagicMock
from http.server import HTTPServer
import requests
import threading
import time

# 添加api目录到模块搜索路径
sys.path.insert(0, 'api')

# 导入被测试模块
try:
    from index import list_split, getdata, handler
    IMPORT_SUCCESS = True
except ImportError as e:
    print("警告：无法导入index模块 - {}".format(e))
    print("请确保在项目根目录下运行此测试文件")
    IMPORT_SUCCESS = False

class TestWhiteBox(unittest.TestCase):
    """白盒测试类：测试核心函数逻辑
    
    测试内容：
    - list_split函数：列表分组功能
    - getdata函数：数据获取和处理逻辑
    """
    
    def setUp(self):
        """每个测试前的准备工作"""
        if not IMPORT_SUCCESS:
            self.skipTest("无法导入被测试模块")
    
    def test_list_split_empty_list(self):
        """测试list_split：空列表情况"""
        result = list_split([], 3)
        self.assertEqual(result, [])
    
    def test_list_split_normal_case(self):
        """测试list_split：正常情况（可整除）"""
        items = [1, 2, 3, 4, 5, 6, 7, 8, 9]
        result = list_split(items, 3)
        self.assertEqual(result, [[1, 2, 3], [4, 5, 6], [7, 8, 9]])
    
    def test_list_split_non_divisible(self):
        """测试list_split：不可整除情况"""
        items = [1, 2, 3, 4, 5, 6, 7]
        result = list_split(items, 3)
        self.assertEqual(result, [[1, 2, 3], [4, 5, 6], [7]])
    
    def test_list_split_larger_group_size(self):
        """测试list_split：分组数大于列表长度"""
        items = [1, 2]
        result = list_split(items, 5)
        self.assertEqual(result, [[1, 2]])
    
    def test_list_split_single_item_groups(self):
        """测试list_split：每个元素一组"""
        items = [1, 2, 3, 4]
        result = list_split(items, 1)
        self.assertEqual(result, [[1], [2], [3], [4]])

    @patch('index.requests.get')
    def test_getdata_success_case(self, mock_get):
        """测试getdata：成功获取数据的情况"""
        # 模拟GitHub页面响应
        mock_response = MagicMock()
        mock_response.text = '''
        <div data-date="2023-01-01" id="contribution-day-component">
            <tool-tip class="sr-only position-absolute">5 contributions</tool-tip>
        </div>
        <div data-date="2023-01-02" id="contribution-day-component">
            <tool-tip class="sr-only position-absolute">10 contributions</tool-tip>
        </div>
        <div data-date="2023-01-03" id="contribution-day-component">
            <tool-tip class="sr-only position-absolute">No contributions</tool-tip>
        </div>
        '''
        mock_get.return_value = mock_response
        
        # 调用函数
        result = getdata('testuser')
        
        # 验证结果
        self.assertEqual(result['total'], 15)
        self.assertEqual(len(result['contributions']), 1)  # 3天数据，每周7天，所以1周
        self.assertEqual(result['contributions'][0][0]['date'], '2023-01-01')
        self.assertEqual(result['contributions'][0][0]['count'], 5)
        self.assertEqual(result['contributions'][0][1]['date'], '2023-01-02')
        self.assertEqual(result['contributions'][0][1]['count'], 10)
        self.assertEqual(result['contributions'][0][2]['date'], '2023-01-03')
        self.assertEqual(result['contributions'][0][2]['count'], 0)
        
        # 验证requests.get被正确调用
        mock_get.assert_called_once()
        call_args = mock_get.call_args
        self.assertIn('testuser', call_args[0][0])
        self.assertIn('headers', call_args[1])

    @patch('index.requests.get')
    def test_getdata_empty_response(self, mock_get):
        """测试getdata：处理空响应的情况"""
        # 模拟空的GitHub页面响应
        mock_response = MagicMock()
        mock_response.text = '<html><body>No contributions</body></html>'
        mock_get.return_value = mock_response
        
        # 调用函数
        result = getdata('testuser')
        
        # 验证结果
        self.assertEqual(result['total'], 0)
        self.assertEqual(result['contributions'], [])

    @patch('index.requests.get')
    def test_getdata_network_error(self, mock_get):
        """测试getdata：处理网络错误的情况"""
        # 模拟网络错误
        mock_get.side_effect = requests.exceptions.RequestException("Network error")
        
        # 调用函数并验证抛出异常
        with self.assertRaises(requests.exceptions.RequestException):
            getdata('testuser')

class TestBlackBox(unittest.TestCase):
    """黑盒测试类：测试HTTP接口服务
    
    测试内容：
    - API请求处理
    - 参数验证
    - 响应格式验证
    """
    
    @classmethod
    def setUpClass(cls):
        """启动测试服务器"""
        if not IMPORT_SUCCESS:
            return
        
        try:
            cls.server = HTTPServer(('localhost', 8888), handler)
            cls.server_thread = threading.Thread(target=cls.server.serve_forever)
            cls.server_thread.daemon = True
            cls.server_thread.start()
            time.sleep(0.1)  # 等待服务器启动
            cls.server_running = True
        except Exception as e:
            print("警告：无法启动测试服务器 - {}".format(e))
            cls.server_running = False
    
    @classmethod
    def tearDownClass(cls):
        """关闭测试服务器"""
        if hasattr(cls, 'server_running') and cls.server_running:
            cls.server.shutdown()
            cls.server.server_close()
    
    def setUp(self):
        """每个测试前的准备工作"""
        if not IMPORT_SUCCESS:
            self.skipTest("无法导入被测试模块")
        if not hasattr(self, 'server_running') or not self.server_running:
            self.skipTest("测试服务器未启动")
    
    @patch('index.getdata')
    def test_api_valid_request(self, mock_getdata):
        """测试API：有效请求"""
        # 模拟getdata返回的数据
        mock_getdata.return_value = {
            "total": 100,
            "contributions": [
                [{"date": "2023-01-01", "count": 5}],
                [{"date": "2023-01-08", "count": 10}]
            ]
        }
        
        # 发送API请求
        response = requests.get('http://localhost:8888/?user=testuser')
        
        # 验证响应
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers['Content-Type'], 'application/json')
        self.assertEqual(response.headers['Access-Control-Allow-Origin'], '*')
        
        # 验证返回数据
        data = response.json()
        self.assertEqual(data['total'], 100)
        self.assertEqual(len(data['contributions']), 2)
        
        # 验证getdata被正确调用
        mock_getdata.assert_called_once_with('testuser')
    
    @patch('index.requests.get')
    def test_api_integration_flow(self, mock_get):
        """测试API：完整集成流程"""
        # 模拟GitHub页面响应
        mock_response = MagicMock()
        mock_response.text = '''
        <div data-date="2023-01-01" id="contribution-day-component">
            <tool-tip class="sr-only position-absolute">5 contributions</tool-tip>
        </div>
        <div data-date="2023-01-02" id="contribution-day-component">
            <tool-tip class="sr-only position-absolute">10 contributions</tool-tip>
        </div>
        '''
        mock_get.return_value = mock_response
        
        # 发送API请求
        response = requests.get('http://localhost:8888/?user=testuser')
        
        # 验证响应
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data['total'], 15)
        self.assertEqual(len(data['contributions']), 1)

def run_all_tests():
    """运行所有测试
    
    返回：
        bool: 所有测试是否通过
    """
    print("=" * 60)
    print("GitHub用户贡献信息API测试套件")
    print("=" * 60)
    
    # 检查模块导入情况
    if not IMPORT_SUCCESS:
        print("\n错误：无法导入被测试模块，请检查路径设置")
        print("当前工作目录：{}".format(sys.path[0]))
        print("请确保在项目根目录下运行此测试文件")
        return False
    
    # 创建测试套件
    suite = unittest.TestSuite()
    
    # 添加白盒测试
    suite.addTest(unittest.makeSuite(TestWhiteBox))
    
    # 添加黑盒测试
    suite.addTest(unittest.makeSuite(TestBlackBox))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 输出测试结果
    print("\n" + "=" * 60)
    print("测试结果总结")
    print("=" * 60)
    print("运行测试数：{}".format(result.testsRun))
    print("失败数：{}".format(len(result.failures)))
    print("错误数：{}".format(len(result.errors)))
    print("成功数：{}".format(result.testsRun - len(result.failures) - len(result.errors)))
    
    # 详细的失败信息
    if result.failures:
        print("\n失败详情：")
        for test, traceback in result.failures:
            print("- {}: {}".format(test.id(), traceback.splitlines()[-1]))
    
    # 详细的错误信息
    if result.errors:
        print("\n错误详情：")
        for test, traceback in result.errors:
            print("- {}: {}".format(test.id(), traceback.splitlines()[-1]))
    
    return result.wasSuccessful()

if __name__ == '__main__':
    # 运行所有测试
    success = run_all_tests()
    
    # 根据测试结果退出
    sys.exit(0 if success else 1)

# -*- coding: UTF-8 -*-
import sys
import os

# 添加当前目录到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import unittest
from unittest.mock import patch, Mock
from http.server import HTTPServer
from threading import Thread
import time
import requests as req

from api.index import list_split, getdata, handler


class TestListSplit(unittest.TestCase):
    def test_basic_split(self):
        items = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        result = list_split(items, 3)
        self.assertEqual(result, [[1, 2, 3], [4, 5, 6], [7, 8, 9], [10]])

    def test_empty_list(self):
        result = list_split([], 5)
        self.assertEqual(result, [])

    def test_n_equal_to_length(self):
        items = [1, 2, 3]
        result = list_split(items, 3)
        self.assertEqual(result, [[1, 2, 3]])

    def test_n_greater_than_length(self):
        items = [1, 2]
        result = list_split(items, 5)
        self.assertEqual(result, [[1, 2]])

    def test_n_equals_1(self):
        items = [1, 2, 3]
        result = list_split(items, 1)
        self.assertEqual(result, [[1], [2], [3]])


class TestGetData(unittest.TestCase):
    @patch('api.index.requests.get')
    def test_getdata_with_valid_data(self, mock_get):
        mock_response = Mock()
        mock_response.text = '''
        <div data-date="2024-01-01" id="contribution-day-component">
            <tool-tip class="sr-only position-absolute">5 contributions</tool-tip>
        </div>
        <div data-date="2024-01-02" id="contribution-day-component">
            <tool-tip class="sr-only position-absolute">No contributions</tool-tip>
        </div>
        '''
        mock_get.return_value = mock_response

        result = getdata("testuser")
        
        self.assertEqual(result["total"], 5)
        self.assertEqual(len(result["contributions"]), 1)
        self.assertEqual(result["contributions"][0][0]["date"], "2024-01-01")
        self.assertEqual(result["contributions"][0][0]["count"], 5)
        self.assertEqual(result["contributions"][0][1]["date"], "2024-01-02")
        self.assertEqual(result["contributions"][0][1]["count"], 0)

    @patch('api.index.requests.get')
    def test_getdata_with_empty_data(self, mock_get):
        mock_response = Mock()
        mock_response.text = '<html></html>'
        mock_get.return_value = mock_response

        result = getdata("testuser")
        
        self.assertEqual(result["total"], 0)
        self.assertEqual(result["contributions"], [])

    @patch('api.index.requests.get')
    def test_getdata_sorts_dates(self, mock_get):
        mock_response = Mock()
        mock_response.text = '''
        <div data-date="2024-01-02" id="contribution-day-component">
            <tool-tip class="sr-only position-absolute">3 contributions</tool-tip>
        </div>
        <div data-date="2024-01-01" id="contribution-day-component">
            <tool-tip class="sr-only position-absolute">5 contributions</tool-tip>
        </div>
        '''
        mock_get.return_value = mock_response

        result = getdata("testuser")
        
        self.assertEqual(result["contributions"][0][0]["date"], "2024-01-01")
        self.assertEqual(result["contributions"][0][0]["count"], 5)
        self.assertEqual(result["contributions"][0][1]["date"], "2024-01-02")
        self.assertEqual(result["contributions"][0][1]["count"], 3)


class TestHandler(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = HTTPServer(('localhost', 8080), handler)
        cls.server_thread = Thread(target=cls.server.serve_forever)
        cls.server_thread.daemon = True
        cls.server_thread.start()
        time.sleep(0.5)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    @patch('api.index.getdata')
    def test_do_get_with_user_param(self, mock_getdata):
        mock_getdata.return_value = {"total": 10, "contributions": []}
        
        response = req.get("http://localhost:8080?user=testuser")
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.headers['Content-Type'], 'application/json')
        self.assertEqual(response.headers['Access-Control-Allow-Origin'], '*')
        
        data = response.json()
        self.assertEqual(data["total"], 10)
        mock_getdata.assert_called_with("testuser")

    @patch('api.index.getdata')
    def test_do_get_with_multiple_params(self, mock_getdata):
        mock_getdata.return_value = {"total": 5, "contributions": []}
        
        response = req.get("http://localhost:8080?foo=bar&user=testuser&baz=qux")
        
        self.assertEqual(response.status_code, 200)
        mock_getdata.assert_called_with("testuser")


def run_tests():
    print("="*70)
    print("开始运行 GitHub 用户贡献信息获取 API 测试")
    print("="*70)
    
    # 创建测试套件
    suite = unittest.TestSuite()
    suite.addTest(unittest.makeSuite(TestListSplit))
    suite.addTest(unittest.makeSuite(TestGetData))
    suite.addTest(unittest.makeSuite(TestHandler))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 输出结果
    print("\n" + "="*70)
    print(f"测试运行完成: 共运行 {result.testsRun} 个测试")
    print(f"成功: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"失败: {len(result.failures)}")
    print(f"错误: {len(result.errors)}")
    if result.failures:
        print("\n失败的测试:")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback}")
    if result.errors:
        print("\n错误的测试:")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback}")
    print("="*70)
    
    return result


if __name__ == '__main__':
    run_tests()

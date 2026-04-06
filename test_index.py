# -*- coding: UTF-8 -*-
import unittest
import json
from unittest.mock import patch, MagicMock
import sys
import os

# 添加 api 目录到路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'api'))

from index import list_split, getdata, handler
from http.server import HTTPServer
from io import BytesIO

class TestListSplit(unittest.TestCase):
    """测试 list_split 函数"""
    
    def test_list_split_normal(self):
        """测试正常情况"""
        items = [1, 2, 3, 4, 5, 6, 7, 8, 9]
        n = 3
        expected = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
        self.assertEqual(list_split(items, n), expected)
    
    def test_list_split_remainder(self):
        """测试有余数的情况"""
        items = [1, 2, 3, 4, 5, 6, 7, 8]
        n = 3
        expected = [[1, 2, 3], [4, 5, 6], [7, 8]]
        self.assertEqual(list_split(items, n), expected)
    
    def test_list_split_empty(self):
        """测试空列表"""
        items = []
        n = 3
        expected = []
        self.assertEqual(list_split(items, n), expected)
    
    def test_list_split_n_larger(self):
        """测试 n 大于列表长度"""
        items = [1, 2, 3]
        n = 5
        expected = [[1, 2, 3]]
        self.assertEqual(list_split(items, n), expected)

class TestGetData(unittest.TestCase):
    """测试 getdata 函数"""
    
    @patch('api.index.requests.get')
    def test_getdata_normal(self, mock_get):
        """测试正常情况"""
        # 模拟 GitHub 返回的数据
        mock_response = MagicMock()
        mock_response.text = '''
        <div data-date="2024-01-01" id="contribution-day-component"></div>
        <div data-date="2024-01-02" id="contribution-day-component"></div>
        <tool-tip class="sr-only position-absolute">1 contribution</tool-tip>
        <tool-tip class="sr-only position-absolute">2 contributions</tool-tip>
        '''
        mock_get.return_value = mock_response
        
        result = getdata('test_user')
        
        # 验证结果
        self.assertEqual(result['total'], 3)
        self.assertEqual(len(result['contributions']), 1)  # 2天，按7天分割，所以是1个列表
        self.assertEqual(len(result['contributions'][0]), 2)
        self.assertEqual(result['contributions'][0][0]['date'], '2024-01-01')
        self.assertEqual(result['contributions'][0][0]['count'], 1)
        self.assertEqual(result['contributions'][0][1]['date'], '2024-01-02')
        self.assertEqual(result['contributions'][0][1]['count'], 2)
    
    @patch('api.index.requests.get')
    def test_getdata_no_contributions(self, mock_get):
        """测试无贡献的情况"""
        # 模拟 GitHub 返回的数据，包含 No contribution
        mock_response = MagicMock()
        mock_response.text = '''
        <div data-date="2024-01-01" id="contribution-day-component"></div>
        <tool-tip class="sr-only position-absolute">No contribution</tool-tip>
        '''
        mock_get.return_value = mock_response
        
        result = getdata('test_user')
        
        # 验证结果
        self.assertEqual(result['total'], 0)
        self.assertEqual(len(result['contributions']), 1)
        self.assertEqual(len(result['contributions'][0]), 1)
        self.assertEqual(result['contributions'][0][0]['date'], '2024-01-01')
        self.assertEqual(result['contributions'][0][0]['count'], 0)
    
    @patch('api.index.requests.get')
    def test_getdata_empty_response(self, mock_get):
        """测试空响应的情况"""
        # 模拟 GitHub 返回空数据
        mock_response = MagicMock()
        mock_response.text = ''
        mock_get.return_value = mock_response
        
        result = getdata('test_user')
        
        # 验证结果
        self.assertEqual(result['total'], 0)
        self.assertEqual(result['contributions'], [])

class TestHandler(unittest.TestCase):
    """测试 handler 类"""
    
    def test_do_get(self):
        """测试 do_GET 方法"""
        # 创建模拟请求
        mock_request = MagicMock()
        mock_request.path = '/api?user=test_user'
        
        # 创建模拟响应
        mock_response = MagicMock()
        mock_response.send_response = MagicMock()
        mock_response.send_header = MagicMock()
        mock_response.end_headers = MagicMock()
        mock_response.wfile = BytesIO()
        
        # 替换 handler 实例的属性
        test_handler = handler(mock_request, ('127.0.0.1', 8080), MagicMock())
        test_handler.send_response = mock_response.send_response
        test_handler.send_header = mock_response.send_header
        test_handler.end_headers = mock_response.end_headers
        test_handler.wfile = mock_response.wfile
        
        # 模拟 getdata 函数
        with patch('api.index.getdata', return_value={'total': 10, 'contributions': []}):
            test_handler.do_GET()
        
        # 验证响应
        mock_response.send_response.assert_called_once_with(200)
        mock_response.send_header.assert_any_call('Access-Control-Allow-Origin', '*')
        mock_response.send_header.assert_any_call('Content-type', 'application/json')
        mock_response.end_headers.assert_called_once()
        
        # 验证返回的数据
        response_data = json.loads(mock_response.wfile.getvalue().decode('utf-8'))
        self.assertEqual(response_data['total'], 10)
        self.assertEqual(response_data['contributions'], [])

if __name__ == '__main__':
    unittest.main()

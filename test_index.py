# -*- coding: UTF-8 -*-
import unittest
from unittest.mock import patch, MagicMock
import json
from api.index import list_split, getdata, handler


class TestListSplit(unittest.TestCase):
    """白盒测试：list_split 函数"""
    
    def test_list_split_normal(self):
        """测试正常分割情况"""
        items = [1, 2, 3, 4, 5, 6, 7, 8]
        result = list_split(items, 3)
        expected = [[1, 2, 3], [4, 5, 6], [7, 8]]
        self.assertEqual(result, expected)
    
    def test_list_split_empty(self):
        """测试空列表"""
        items = []
        result = list_split(items, 3)
        expected = []
        self.assertEqual(result, expected)
    
    def test_list_split_single(self):
        """测试单个元素"""
        items = [1]
        result = list_split(items, 3)
        expected = [[1]]
        self.assertEqual(result, expected)
    
    def test_list_split_exact(self):
        """测试刚好整除"""
        items = [1, 2, 3, 4, 5, 6]
        result = list_split(items, 3)
        expected = [[1, 2, 3], [4, 5, 6]]
        self.assertEqual(result, expected)


class TestGetData(unittest.TestCase):
    """白盒测试：getdata 函数"""
    
    @patch('api.index.requests.get')
    def test_getdata_success(self, mock_get):
        """测试成功获取数据"""
        mock_response = MagicMock()
        mock_response.text = '''
        <div data-date="2024-01-01" id="contribution-day-component"></div>
        <div data-date="2024-01-02" id="contribution-day-component"></div>
        <tool-tip class="sr-only position-absolute">5 contributions</tool-tip>
        <tool-tip class="sr-only position-absolute">3 contributions</tool-tip>
        '''
        mock_get.return_value = mock_response
        
        result = getdata("testuser")
        
        self.assertEqual(result["total"], 8)
        self.assertEqual(len(result["contributions"]), 1)
        self.assertEqual(len(result["contributions"][0]), 2)
    
    @patch('api.index.requests.get')
    def test_getdata_no_contributions(self, mock_get):
        """测试无贡献数据"""
        mock_response = MagicMock()
        mock_response.text = '''
        <div data-date="2024-01-01" id="contribution-day-component"></div>
        <tool-tip class="sr-only position-absolute">No contributions</tool-tip>
        '''
        mock_get.return_value = mock_response
        
        result = getdata("testuser")
        
        self.assertEqual(result["total"], 0)
        self.assertEqual(len(result["contributions"][0]), 1)
        self.assertEqual(result["contributions"][0][0]["count"], 0)
    
    @patch('api.index.requests.get')
    def test_getdata_empty_response(self, mock_get):
        """测试空响应"""
        mock_response = MagicMock()
        mock_response.text = ''
        mock_get.return_value = mock_response
        
        result = getdata("testuser")
        
        self.assertEqual(result["total"], 0)
        self.assertEqual(result["contributions"], [])
    
    @patch('api.index.requests.get')
    def test_getdata_single_week(self, mock_get):
        """测试单周数据"""
        mock_response = MagicMock()
        html_content = ''
        for i in range(7):
            html_content += f'<div data-date="2024-01-{i+1:02d}" id="contribution-day-component"></div>'
        for i in range(7):
            html_content += f'<tool-tip class="sr-only position-absolute">{i} contributions</tool-tip>'
        mock_response.text = html_content
        mock_get.return_value = mock_response
        
        result = getdata("testuser")
        
        self.assertEqual(result["total"], 21)
        self.assertEqual(len(result["contributions"]), 1)
        self.assertEqual(len(result["contributions"][0]), 7)


class TestHandler(unittest.TestCase):
    """黑盒测试：handler 类"""
    
    @patch('api.index.getdata')
    def test_handler_get_request(self, mock_getdata):
        """测试GET请求处理"""
        mock_getdata.return_value = {"total": 10, "contributions": []}
        
        mock_request = MagicMock()
        mock_request.path = '/api?user=testuser'
        
        handler_instance = handler(mock_request, ('127.0.0.1', 8080), MagicMock())
        
        mock_getdata.assert_called_once_with('testuser')
        mock_request.send_response.assert_called_once_with(200)
        mock_request.send_header.assert_any_call('Access-Control-Allow-Origin', '*')
        mock_request.send_header.assert_any_call('Content-type', 'application/json')
        mock_request.end_headers.assert_called_once()
        mock_request.wfile.write.assert_called_once()


class TestIntegration(unittest.TestCase):
    """集成测试：完整流程"""
    
    @patch('api.index.requests.get')
    def test_integration_flow(self, mock_get):
        """测试完整的数据流"""
        mock_response = MagicMock()
        html_content = ''
        for i in range(14):
            html_content += f'<div data-date="2024-01-{i+1:02d}" id="contribution-day-component"></div>'
        for i in range(14):
            html_content += f'<tool-tip class="sr-only position-absolute">{i} contributions</tool-tip>'
        mock_response.text = html_content
        mock_get.return_value = mock_response
        
        result = getdata("testuser")
        
        self.assertEqual(result["total"], 91)
        self.assertEqual(len(result["contributions"]), 2)
        self.assertEqual(len(result["contributions"][0]), 7)
        self.assertEqual(len(result["contributions"][1]), 7)


if __name__ == '__main__':
    unittest.main(verbosity=2)

#!/usr/bin/env python3
# -*- coding: UTF-8 -*-

import requests
import json
import time

def test_api(url, params=None):
    """测试API的稳定性和可靠性"""
    try:
        start_time = time.time()
        response = requests.get(url, params=params, timeout=10)
        end_time = time.time()
        
        print(f"请求URL: {url}")
        print(f"参数: {params}")
        print(f"响应状态码: {response.status_code}")
        print(f"响应时间: {end_time - start_time:.2f}秒")
        
        if response.status_code == 200:
            try:
                data = response.json()
                print(f"响应数据: {json.dumps(data, ensure_ascii=False, indent=2)}")
                print(f"总贡献数: {data.get('total', 0)}")
                print(f"贡献数据长度: {len(data.get('contributions', []))}")
            except json.JSONDecodeError:
                print("响应数据不是有效的JSON格式")
                print(f"响应内容: {response.text}")
        else:
            print(f"响应内容: {response.text}")
    except requests.RequestException as e:
        print(f"请求异常: {str(e)}")
    print("-" * 50)

if __name__ == "__main__":
    # 测试本地API
    base_url = "http://localhost:8000"
    
    print("测试1: 正常请求，有效的GitHub用户名")
    test_api(base_url, {"user": "octocat"})
    
    print("测试2: 没有user参数")
    test_api(base_url)
    
    print("测试3: 无效的GitHub用户名")
    test_api(base_url, {"user": "this-is-a-non-existent-user-123456"})
    
    print("测试4: 空的user参数")
    test_api(base_url, {"user": ""})
    
    print("测试5: 多个参数")
    test_api(base_url, {"user": "octocat", "other": "value"})

#!/usr/bin/env python3
# -*- coding: UTF-8 -*-

import requests
import re
import json
import sys
import traceback

def list_split(items, n):
    return [items[i:i + n] for i in range(0, len(items), n)]

def getdata(name):
    try:
        # 2024-03-29 定义 headers 请求头
        headers = {
            'Referer': 'https://github.com/'+ name,
            'Sec-Ch-Ua': '"Chromium";v="122", "Not(A:Brand";v="24", "Microsoft Edge";v="122"',
            'Sec-Ch-Ua-Mobile': '?0',
            'Sec-Ch-Ua-Platform': '"Windows"',
            'Sec-Fetch-Dest': 'empty',
            'Sec-Fetch-Mode': 'cors',
            'Sec-Fetch-Site': 'same-origin',
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36 Edg/122.0.0.0',
            'X-Requested-With': 'XMLHttpRequest'
        }
        # 发送请求时添加 headers 请求头
        gitpage = requests.get("https://github.com/" + name  + "?action=show&controller=profiles&tab=contributions&user_id="+ name, headers=headers)
        gitpage.raise_for_status()  # 检查HTTP状态码
        data = gitpage.text
    except requests.RequestException as e:
        # 处理网络请求异常
        print(f"网络请求异常: {str(e)}", file=sys.stderr)
        return {"total": 0, "contributions": []}
    
    # 2023-11-22 更新正则
    datadatereg = re.compile(r'data-date="(.*?)" id="contribution-day-component')
    datacountreg = re.compile(r'<tool-tip .*?class="sr-only position-absolute">(.*?) contribution')
    
    datadate = datadatereg.findall(data)
    datacount = datacountreg.findall(data)
    
    # 处理datacount数据
    processed_datacount = []
    for i in datacount:
        try:
            processed_datacount.append(0 if i == "No" else int(i))
        except ValueError as e:
            print(f"数据转换异常: {str(e)}", file=sys.stderr)
            processed_datacount.append(0)
    datacount = processed_datacount

    # 检查datadate和datacount是否为空或长度不一致
    if not datadate or not datacount or len(datadate) != len(datacount):
        # 处理空数据或数据长度不一致情况
        print("数据为空或长度不一致", file=sys.stderr)
        return {"total": 0, "contributions": []}
        
    # 将datadate和datacount按照字典序排序
    try:
        sorted_data = sorted(zip(datadate, datacount))
        datadate, datacount = zip(*sorted_data)
    except Exception as e:
        # 处理排序异常
        print(f"排序异常: {str(e)}", file=sys.stderr)
        return {"total": 0, "contributions": []}
    
    contributions = sum(datacount)
    datalist = []
    for index, item in enumerate(datadate):
        itemlist = {"date": item, "count": datacount[index]}
        datalist.append(itemlist)
    
    # 处理list_split可能的异常
    try:
        datalistsplit = list_split(datalist, 7)
    except Exception as e:
        print(f"数据分割异常: {str(e)}", file=sys.stderr)
        datalistsplit = []
        
    returndata = {
        "total": contributions,
        "contributions": datalistsplit
    }
    return returndata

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
            print(f"结果: {json.dumps(result, ensure_ascii=False, indent=2)}")
            print(f"总贡献数: {result.get('total', 0)}")
            print(f"贡献数据长度: {len(result.get('contributions', []))}")
        except Exception as e:
            print(f"异常: {str(e)}")
            traceback.print_exc()
        print("-" * 50)

if __name__ == "__main__":
    test_getdata()

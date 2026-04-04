# -*- coding: UTF-8 -*-
import requests
import re
from http.server import BaseHTTPRequestHandler
import json
import sys
import traceback

def list_split(items, n):
    return [items[i:i + n] for i in range(0, len(items), n)]
def getdata(name):
    try:
        # 2024-03-29 定义 headers 请求头
        # 请见 https://github.com/yuhengwei2001/python_github_calendar_api/commit/0f37cfc003f09e99a1892602d8bc2b38137899d2#diff-b014e93fcab9bae29f453d7a616da5eac2f02947f32d02a1a1bf200eeaab5a39L11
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
        # gitpage = requests.get("https://github.com/" + name)
        gitpage = requests.get("https://github.com/" + name  + "?action=show&controller=profiles&tab=contributions&user_id="+ name, headers=headers)
        gitpage.raise_for_status()  # 检查HTTP状态码
        data = gitpage.text
    except requests.RequestException as e:
        # 处理网络请求异常
        print(f"网络请求异常: {str(e)}", file=sys.stderr)
        return {"total": 0, "contributions": []}
    
    # 2023-11-22 更新正则 https://github.com/Zfour/python_github_calendar_api/issues/18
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
class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        # 2024-03-15 规范接口的传参方式 https://github.com/Zfour/python_github_calendar_api/issues/20#issuecomment-1999115747
        path = self.path
        user = None
        try:
            spl=path.split('?')[1:]
            for kv in spl:
                if '=' in kv:
                    key,value=kv.split("=", 1)  # 只分割第一个等号
                    if key=="user": 
                        user = value
                        break
        except Exception as e:
            print(f"路径解析异常: {str(e)}", file=sys.stderr)
            pass
        
        try:
            if not user:
                # 如果没有user参数，返回空数据
                data = {"total": 0, "contributions": []}
            else:
                data = getdata(user)
            
            self.send_response(200)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(data).encode('utf-8'))
        except Exception as e:
            print(f"响应异常: {str(e)}", file=sys.stderr)
            traceback.print_exc(file=sys.stderr)
            # 即使发生异常，也返回空数据，确保API不会崩溃
            self.send_response(200)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            empty_data = {"total": 0, "contributions": []}
            self.wfile.write(json.dumps(empty_data).encode('utf-8'))
        return

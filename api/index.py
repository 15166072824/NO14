# -*- coding: UTF-8 -*-
import requests
import re
from http.server import BaseHTTPRequestHandler
import json
from urllib.parse import urlparse, parse_qs, unquote

def list_split(items, n):
    return [items[i:i + n] for i in range(0, len(items), n)]

def getdata(name):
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
    gitpage = requests.get("https://github.com/" + name  + "?action=show&controller=profiles&tab=contributions&user_id="+ name, headers=headers)
    
    # 检查状态码
    if gitpage.status_code == 404:
        return {"error": "用户不存在", "total": 0, "contributions": []}
    
    data = gitpage.text
    
    # 检查页面内容是否包含 404 相关标识（GitHub 可能返回 200 但显示 404 页面）
    page_not_found_patterns = [
        r'Page not found',
        r'This is not the web page you are looking for',
        r'404',
        r'User not found',
        r'This user doesn\'t exist',
    ]
    
    for pattern in page_not_found_patterns:
        if re.search(pattern, data, re.IGNORECASE):
            return {"error": "用户不存在", "total": 0, "contributions": []}
    
    datadatereg = re.compile(r'data-date="(.*?)" id="contribution-day-component')
    datacountreg = re.compile(r'<tool-tip .*?class="sr-only position-absolute">(.*?) contribution')
    
    datadate = datadatereg.findall(data)
    datacount = datacountreg.findall(data)
    datacount = list(map(int, [0 if i == "No" else i for i in datacount]))

    # 如果没有找到贡献数据，检查页面是否有用户信息
    if not datadate or not datacount:
        # 检查是否有用户信息（说明用户存在但没有贡献）
        user_info_patterns = [
            r'itemprop="name"',
            r'vcard-fullname',
            r'p-name',
            r'followers',
            r'following',
        ]
        
        has_user_info = False
        for pattern in user_info_patterns:
            if re.search(pattern, data, re.IGNORECASE):
                has_user_info = True
                break
        
        if has_user_info:
            # 用户存在但没有贡献
            return {"total": 0, "contributions": []}
        else:
            # 没有用户信息，可能用户不存在
            return {"error": "用户不存在", "total": 0, "contributions": []}
        
    sorted_data = sorted(zip(datadate, datacount))
    datadate, datacount = zip(*sorted_data)
    
    contributions = sum(datacount)
    datalist = []
    for index, item in enumerate(datadate):
        itemlist = {"date": item, "count": datacount[index]}
        datalist.append(itemlist)
    datalistsplit = list_split(datalist, 7)
    returndata = {
        "total": contributions,
        "contributions": datalistsplit
    }
    return returndata

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path
        parsed_path = urlparse(path)
        query_params = parse_qs(parsed_path.query)
        
        if 'user' not in query_params or not query_params['user'][0].strip():
            self.send_response(400)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            error_response = {"error": "请输入用户名"}
            self.wfile.write(json.dumps(error_response).encode('utf-8'))
            return
        
        user = unquote(query_params['user'][0].strip())
        
        if not re.match(r'^[a-zA-Z0-9_-]+$', user):
            self.send_response(400)
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            error_response = {"error": "用户名格式不正确，只能包含字母、数字、下划线和连字符"}
            self.wfile.write(json.dumps(error_response).encode('utf-8'))
            return
        
        data = getdata(user)
        
        if "error" in data:
            self.send_response(404)
        else:
            self.send_response(200)
        
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))
        return

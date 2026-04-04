# -*- coding: UTF-8 -*-
import requests
import re
from http.server import BaseHTTPRequestHandler
import json
import time

def list_split(items, n):
    return [items[i:i + n] for i in range(0, len(items), n)]

def getdata(name, max_retries=3, timeout=10):
    if not name:
        return {"total": 0, "contributions": []}
    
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
    
    url = "https://github.com/" + name + "?action=show&controller=profiles&tab=contributions&user_id=" + name
    
    for retry in range(max_retries):
        try:
            gitpage = requests.get(url, headers=headers, timeout=timeout)
            gitpage.raise_for_status()
            data = gitpage.text
            
            datadatereg = re.compile(r'data-date="(.*?)" id="contribution-day-component')
            datacountreg = re.compile(r'<tool-tip .*?class="sr-only position-absolute">(.*?) contribution')
            
            datadate = datadatereg.findall(data)
            datacount = datacountreg.findall(data)
            
            if not datadate or not datacount:
                return {"total": 0, "contributions": []}
            
            try:
                datacount = list(map(int, [0 if i == "No" else i for i in datacount]))
            except (ValueError, TypeError):
                return {"total": 0, "contributions": []}
            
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
            
        except requests.exceptions.RequestException:
            if retry < max_retries - 1:
                time.sleep(1)
                continue
            return {"total": 0, "contributions": []}
        except Exception:
            return {"total": 0, "contributions": []}
    
    return {"total": 0, "contributions": []}

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path
        user = None
        
        if '?' in path:
            query_string = path.split('?')[1]
            params = query_string.split('&')
            for param in params:
                if '=' in param:
                    key, value = param.split('=', 1)
                    if key == 'user':
                        user = value
                        break
        
        if not user:
            data = {"total": 0, "contributions": []}
        else:
            data = getdata(user)
        
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))
        return

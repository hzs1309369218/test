import requests
import json

url = "http://localhost:8000/weibo_curl/api/account_update"
data = {
    "cookies": [
        "SUB=_2A25F-Ny7DeRhGeFL4lUW-CnPyjqIHXVndFBzrDV_PUNbm9AYLUHRkW9NfWnq5mpKVNIcKW-Fs6OeBFxY3V0iOXz9; "
        "SUBP=0033WrSXqPxfM725Ws9jqgMF55529P9D9WFaKFSjj9OiLxb2N7NHxe.q5JpX5KzhUgL.FoMf1KMN1hM0eKq2dJLoIpyeIPxXds-LxK-LBKqLBKBLxK-LBKqLBKBt"
    ],
    "proxies": []
}
headers = {"Content-Type": "application/json"}

response = requests.post(url, data=json.dumps(data), headers=headers)

# 先打印原始响应内容，再尝试解析JSON
print("服务端返回原始内容：", response.text)  # 新增这行，查看具体错误
try:
    print(response.json())
except:
    pass
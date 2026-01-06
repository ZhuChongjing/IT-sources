import pandas as pd  # 导入pandas模块
import requests  # 导入requests模块
import json  # 导入ujson模块

url="填写物联网服务平台接口网址"  # 输入物联网服务平台接口网址
user="填写物联网服务平台账号"  # 输入物联网服务平台账号
psd="填写密码"  # 输入物联网服务平台密码
topic="填写主题ID"  # 输入要查询的主题ID

res=requests.get(url+"/?user="+user+"&psd="+psd+"&topic="+topic)  # 发起网络请求

if res.status_code==200:  # 如果请求成功（200为http请求成功的响应值）
    # 解析返回数据并整理成DataFrame格式
    data=json.loads(res.text)
    df=pd.DataFrame(data['result'])
    # 根据设备ClientId筛选对应设备发送的数据
    df_c=df[df['clientId']=="光照主题ID"]
    # 进一步筛选出光照强度大于等于1000的数据
    light=df_c[df_c['valueMsg']>=1000]
print(light)

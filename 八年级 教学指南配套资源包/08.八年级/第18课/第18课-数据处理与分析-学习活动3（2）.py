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
    # 对温度数值所在列进行升序排序
    df1=df.sort_values("valueMsg")
print("最高温度：",df1.tail(1))  # 获取最后一行（即最大值）数据
print("最低温度：",df1.head(1))  # 获取第一行（即最小值）数据


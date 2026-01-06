import matplotlib.pyplot as plt  # 导入绘图模块
import pandas as pd  # 导入pandas模块
import requests  # 导入requests模块
import json  # 导入ujson模块

url="填写物联网服务平台接口网址"  # 输入物联网服务平台接口网址
user="填写物联网服务平台账号"  # 输入物联网服务平台账号
psd="填写密码"  # 输入物联网服务平台密码
topic="填写主题ID"  # 输入要查询的主题ID

res = requests.get(url+"/?user="+user+"&psd="+psd+"&topic="+topic)  # 发起网络请求

plt.figure(figsize=(8, 6))  # 设置画布尺寸
plt.title("Temperature")  # 设置图表标题

if res.status_code == 200:  # 如果请求成功（200为http请求成功的响应值）

    # 解析返回数据并整理成DataFrame格式
    data = json.loads(res.text)
    df = pd.DataFrame(data['result'])

    # 根据设备clientId筛选对应设备发送的数据
    df_c = df[df['clientId'] == "1c90a1c638"]

    # 以df_c中createdAt列为横坐标数据，以ValueMsg列为纵坐标数据
    X = df_c['createdAt']
    Y = df_c['valueMsg']

plt.plot(X, Y)  # 绘制折线图
plt.show()  # 显示图表

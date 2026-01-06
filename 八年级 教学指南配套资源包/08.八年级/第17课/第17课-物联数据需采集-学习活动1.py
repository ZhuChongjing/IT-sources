from educore import wifi, mqttclient, oled  # 导入educore模块中的相关类
import urequests  # 导入urequests模块
import ujson  # 导入ujson模块

wifi.connect(ssid='网络名称', psd='密码')  # 连接Wi-Fi

city_code = 'CH010100'  # 城市编号,其中CH010100表示北京，更多城市编号可以查询平台

key = 'tb6ed7qjmudihkjw'  # 接口密钥，可从API平台注册获取

# 发起网络请求
res = urequests.get("http://api.yytianqi.com/forecast7d?city="+city_code+"&key="+key)

if res.status_code == 200:  # 如果请求成功（200为http请求成功的响应值）
    # 获取网络接口返回数据，并解析出第二天的天气预报
    data = ujson.loads(res.text)
    tq1 = data['data']['list'][0]['tq1']
    tq2 = data['data']['list'][0]['tq2']
    tq = tq1+"-"+tq2  # 拼接两条数据
    oled.print(tq)  # 在显示屏显示天气信息

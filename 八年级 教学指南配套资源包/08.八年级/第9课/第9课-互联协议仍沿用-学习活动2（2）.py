from educore import wifi, oled#导入educore模块的相关类
import urequests#导入网络请求模块
import ujson#导入ujson模块

wifi.connect(ssid='网络名称', psd='密码')  # 连接Wi-Fi网络
url = "https://quan.suning.com/getSysTime.do"  # 定义url变量，存储API的URL
response = urequests.get(url)#通过API的URL发起网络请求
res = response.text  # 获得API返回的数据
data = ujson.loads(res)  # 将返回结果解析为字典对象
nowtime = data['sysTime2']  # 提取字典内容并保存到变量
oled.print(nowtime)  # 在显示屏中显示日期时间
response.close()  # 关闭请求对象，释放资源

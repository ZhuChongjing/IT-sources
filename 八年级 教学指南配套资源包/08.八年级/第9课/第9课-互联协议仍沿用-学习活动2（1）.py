from educore import wifi,oled #导入educore模块的相关类
import urequests#导入网络请求模块

wifi.connect(ssid = '网络名称',psd = '密码')#连接Wi-Fi网络
url = "https://quan.suning.com/getSysTime.do"#定义url变量，存储API的URL
response = urequests.get(url)#通过API的URL发起网络请求
data = response.text#获得API返回的数据
oled.print(data)#在显示屏显示数据
response.close()#关闭请求对象，释放资源

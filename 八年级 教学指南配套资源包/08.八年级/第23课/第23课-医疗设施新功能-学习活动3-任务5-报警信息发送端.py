from educore import mqttclient,oled,wifi,light,speaker  # 导入educore模块中的相关类
import time  # 导入time模块

def receivedfunction():  # 定义函数
	msg=mqttclient.message(topic='主题ID')  # 接收从MQTT服务器获取的消息，赋值给msg
	# 如果msg不是空的，则蜂鸣器发出警报声，并在屏幕上显示对应的设备ID
	if msg!=None:
		s.tone(freq=[2000,3000],dual=1000)
		oled.print(msg)

wifi.connect(ssid='网络名称', psd='密码')   # 连接Wi-Fi

# 连接MQTT服务器，输入MQTT服务器地址、MQTT服务器端口号、设备ID、用户名、密码
mqttclient.connect(server='MQTT服务器地址', port=1883,
                   client_id='设备ID', user='用户名', psd='密码')

v=light(0).read()  # 读取初始光值
s=speaker()  # 初始化蜂鸣器

while True:
	# 如果读取到的光照强度与初始值的差值超过200，说明输液管内没有液体了，则蜂鸣器发出警报声，并向MQTT服务器对应主题发送设备ID
	if abs(light(0).read()-v)>200:  # 如果读取到的光照强度与初始值的差值超过200
		s.tone(freq=1000,durl=1000)  # 蜂鸣器发出警报声
		mqttclient.publish(topic='主题ID',content="ID1")  # 向MQTT服务器对应主题发送设备ID
	time.sleep(1)  # 暂停1s

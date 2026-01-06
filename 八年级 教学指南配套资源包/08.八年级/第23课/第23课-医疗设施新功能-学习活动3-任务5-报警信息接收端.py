from educore import mqttclient,oled,wifi,speaker  # 导入educore模块中的相关类

s=speaker()  # 使用内置蜂鸣器

wifi.connect(ssid='网络名称',psd='密码')   # 连接Wi-Fi

# 连接MQTT服务器，输入MQTT服务器地址、MQTT服务器端口号、设备ID、用户名、密码
mqttclient.connect(server='MQTT服务器地址', port=1883,
                   client_id='设备ID', user='用户名', psd='密码')

def receivedfunction():  # 定义函数
	msg=mqttclient.message(topic='主题ID')  # 接收从MQTT服务器获取的消息，赋值给msg
	oled.print(msg)  # 收到消息时显示对应的设备ID
	s.tone(freq=1000,dual=1000)  # 蜂鸣器发出警报声
mqttclient.received(topic='主题ID',callback=receivedfunction)  # 收到消息后执行定义函数

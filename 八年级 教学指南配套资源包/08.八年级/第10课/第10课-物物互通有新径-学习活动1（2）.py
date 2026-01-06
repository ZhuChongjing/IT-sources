from educore import wifi, mqttclient, oled # 导入educore的相关类


def receivedfunction(): # 定义函数
    msg = mqttclient.message(topic='主题ID')  # 读取主题消息
    oled.print(msg) # 在显示屏显示主题消息


wifi.connect(ssid='网络名称', psd='密码')  # 连接WiFi网络
# 连接MQTT服务器，输入MQTT服务器地址、MQTT服务器端口号、设备ID、用户名、密码
mqttclient.connect(server='MQTT服务器地址', port=1883,
                   client_id='设备ID', user='用户名', psd='密码')  
if mqttclient.connected():  # 判断MQTT服务器是否连接成功
    oled.print("已连接")
else:
    oled.print("未连接")

# 绑定接收事件函数，当主题收到消息时，执行receivedfunction函数
mqttclient.received(topic='主题ID', callback=receivedfunction)

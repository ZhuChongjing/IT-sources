from educore import wifi, mqttclient#导入educore模块的相关类

wifi.connect(ssid='网络名称', psd='密码')  # 连接Wi-Fi网络
# 连接MQTT服务器，输入MQTT服务器地址、MQTT服务器端口号、设备ID、用户名、密码
mqttclient.connect(server='MQTT服务器地址', port=1883,
                   client_id='设备ID', user='用户名', psd='密码')
if mqttclient.connected():  # 判断MQTT服务器是否连接成功
    oled.print("已连接")
else:
    oled.print("未连接")

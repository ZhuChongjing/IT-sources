from educore import button, wifi, mqttclient, oled, time  #导入educore模块中的相关类

wifi.connect(ssid='网络名称', psd='密码')  # 连接Wi-Fi

# 连接MQTT服务器，输入MQTT服务器地址、MQTT服务器端口号、设备ID、用户名、密码
mqttclient.connect(server='MQTT服务器地址', port=1883,
                   client_id='设备ID', user='用户名', psd='密码')

btn = button(button.a)  # 绑定按钮
while True:
    if btn.status() == 1:  # 如果按键被按下
        # 向主题发送消息
        mqttclient.publish(topic='主题ID', content='open')
        # 等待5秒，防止重复发送
        time.sleep(5)

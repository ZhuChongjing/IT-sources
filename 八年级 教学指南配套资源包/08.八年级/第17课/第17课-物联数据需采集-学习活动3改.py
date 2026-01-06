from educore import button, wifi, mqttclient, oled, time, dht, pin, light  # 导入educore模块中的相关类
wifi.connect(ssid='网络名称', psd='密码')  # 连接Wi-Fi

# 连接MQTT服务器，输入MQTT服务器地址、MQTT服务器端口号、设备ID、用户名、密码
mqttclient.connect(server='MQTT服务器地址', port=1883,
                   client_id='设备ID', user='用户名', psd='密码')

while True:
    temp,_= dht(0).read()  # 从Pin0口的温湿度传感器读取空气温度值
    hum = pin(1).read_analog() # 从Pin1口的土壤湿度传感器读取土壤湿度值
    lgt = light(2)  # 从Pin2口的光敏感器读取光照强度值
    mqttclient.publish(topic='温度主题ID',
                       content=str(temp))  # 向MQTT服务器中温度主题发送数据
    mqttclient.publish(topic='光照主题ID',
                       content=str(lgt))  # 向MQTT服务器中光照主题发送数据
    mqttclient.publish(topic=' 湿度主题ID',
                       content=str(hum))  # 向MQTT服务器中湿度主题发送数据
    time.sleep(30)  # 等待30秒

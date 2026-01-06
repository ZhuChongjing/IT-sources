from educore import button, wifi, mqttclient, oled, time, light, dht, parrot  # 导入educore模块中的相关类

wifi.connect(ssid='网络名称', psd='密码')  # 连接Wi-Fi网络

# 连接MQTT服务器，输入MQTT服务器地址、MQTT服务器端口号、设备ID、用户名、密码
mqttclient.connect(server='MQTT服务器地址', port=1883,
                   client_id='设备ID', user='用户名', psd='密码')

hum_max = 3000  # 设定土壤湿度上限值
hum_min = 2000  # 设定土壤湿度下限值

while True:
    temp,_= dht(0).read()  # 从Pin0口的温湿度传感器读取空气温度值
    hum = pin(1).read_analog() # 从Pin1口的土壤湿度传感器读取土壤湿度值
    lgt = light(2)  # 从Pin2口的光敏感器读取光照强度值
    tq = ["雨"]  # 假设下雨
    p1 = parrot(parrot.M1)  # 板载示例：parrot(parrot.M1)

    # 如果土壤湿度大于上限值则不灌溉
    if hum > hum_max:
        oled.print("土壤湿度："+str(hum)+"不灌溉")  # 显示湿度与“不灌溉”
        p1.speed(0)  # 电机速度为0

    # 如果土壤湿度介于上下限值之间
    elif hum > hum_min:
        # 如果天气预报有雨就不灌溉，否则灌溉
        if "雨" in tq[0]:
            oled.print("土壤湿度："+str(hum)+"不灌溉")  # 显示湿度与“不灌溉”
            p1.speed(0)  # 电机速度为0
        else:
            oled.print("土壤湿度："+str(hum)+"灌溉")  # 显示湿度与“灌溉”
            p1.speed(100)  # 电机速度为100
        # 如果光线强度大则增加土壤湿度下限值，否则恢复下限值
        if lgt > 1200:
            hum_min = 400
        else:
            hum_min = 300

    # 如果土壤湿度低于下限值，则打印“灌溉”
    else:
        oled.print("土壤湿度："+str(hum)+"灌溉")  # 显示湿度与“灌溉”
        p1.speed(100)  # 电机速度为100
    time.sleep(30)  # 等待30秒

from educore import pin,wifi,mqttclient,speaker,dht,oled  # 导入educore模块中的相关类
import time  # 导入time模块

p1,p2,s1=pin(1),pin(2),speaker()  # pin1连接空调继电器，pin2连接恒湿器继电器，使用内置蜂鸣器

wifi.connect(ssid='网络名称', psd='密码')   # 连接Wi-Fi

# 连接MQTT服务器，输入MQTT服务器地址、MQTT服务器端口号、设备ID、用户名、密码
mqttclient.connect(server='MQTT服务器地址', port=1883,
                   client_id='设备ID', user='用户名', psd='密码')

t=h=0  # 计时器的值置0

while True:
    temp,hum=dht(0).read()  # 读取连接在pin0上的温湿度传感器数据
    oled.print("温度:"+str(temp)+"\n湿度:"+str(hum))  # 在显示屏上显示温湿度数据
    mqttclient.publish(topic='主题ID', content=str(temp)+','+str(hum))  # 将温湿度数据上传到MQTT服务器

    # 如果温度超过正常范围，就开启空调，并开始计时
    if temp>22 or temp<18:
        p1.write_digital(1) # 开启空调
        t+=1  # 温度计时器开启计时
    # 否则关闭空调，温度计时器清零
    else:
	    p1.write_digital(0)  # 关闭空调
	    t=0  # 温度计时器清零
    # 如果湿度超过正常范围，就开启恒湿器，并开始计时
    if hum>60 or hum<50:
	    p2.write_digital(1)  # 开启恒湿器
	    h+=1  # 湿度计时器开启计时
    # 否则关闭恒湿器，湿度计时器清零
    else:
        p2.write_digital(0) #关闭恒湿器
        h=0  # 湿度计时器清零
    # 如果空调或者恒湿器运行超时，蜂鸣器就发声报警
    if t>=30 or h>=30:
        s1.tone(freq=1000,dual=1000)
    time.sleep(1)  # 暂停1s
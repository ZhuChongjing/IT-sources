from educore import mqttclient, ds18b20 ,oled,wifi  # 导入educore模块中的相关类
import time  # 导入time模块

wifi.connect(ssid='网络名称',psd='密码')   # 连接Wi-Fi

# 连接MQTT服务器，输入MQTT服务器地址、MQTT服务器端口号、设备ID、用户名、密码
mqttclient.connect(server='MQTT服务器地址', port=1883,
                   client_id='设备ID', user='用户名', psd='密码')
# 等待水温统一降到80℃开始进行测量
while ds18b20(0).read()>80:  # 水温大于80℃时重复执行
	oled.print(str(ds18b20(0).read()))  #在显示屏上显示水温
	time.sleep(1)  # 暂停1s

t=0  # 计数器置0

while True:
    v= ds18b20(0).read()  # 采集水温数据
    # 如果水温低于40℃，则停止测量
    if v<40:  # 当水温低于40度时
        break  # 跳出循环
    oled.print(str(t)+":"+str(v))  # 在显示屏上显示当前数量和水温
    mqttclient.publish(topic='主题ID',content=str(t)+":"+str(v))  # 把数据上传到MQTT服务器
    t+=1  # 计数器增加1
    time.sleep(10)  # 暂停10s
oled.print("测量结束")  # 在显示屏上显示“测量结束”
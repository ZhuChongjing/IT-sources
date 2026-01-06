from educore import mqttclient,oled,ultrasonic,pin,wifi,rfid  # 导入educore模块中的相关类

wifi.connect(ssid='网络名称',psd='密码')   # 连接Wi-Fi

# 连接MQTT服务器，输入MQTT服务器地址、MQTT服务器端口号、设备ID、用户名、密码
mqttclient.connect(server='MQTT服务器地址', port=1883,
                   client_id='设备ID', user='用户名', psd='密码')

scan_rfid = rfid(sda=0,scl=1)  # 连接RFID读卡器
k=pin(2)  # 连接按键k
sonic= ultrasonic(trig=3,echo=4)  # 连接超声波传感器

# 等待扫描奶牛的电子标签
oled.print("等待扫描...")  # 在屏幕上显示“等待扫描...”
rf=scan_rfid.scanning(wait=True) # 尝试识别电子标签
sn= rf.serial_number()  # 获取电子标签编号

while True:
	v=100-sonic.distance()  # 通过超声波传感器检测液面距离，计算出产奶量
	oled.print("奶牛编号:"+sn+"\n产奶量:"+str(v))  # 将奶牛编号和产奶数据在显示屏显示
	# 如果按下按键k，则发送消息给MQTT服务器
	if k.read_digital()==1:
		mqttclient.publish(topic='主题ID',content=sn+","+str(v))  # 把奶牛编号和产奶数据发送到MQTT服务器对应主题中
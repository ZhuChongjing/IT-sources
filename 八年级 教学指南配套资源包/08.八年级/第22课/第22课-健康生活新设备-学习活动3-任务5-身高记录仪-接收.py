from educore import mqttclient,oled,wifi  # 导入educore模块中的相关类

wifi.connect(ssid='网络名称', psd='密码')   # 连接Wi-Fi

# 连接MQTT服务器，输入MQTT服务器地址、MQTT服务器端口号、设备ID、用户名、密码
mqttclient.connect(server='MQTT服务器地址', port=1883,
                   client_id='设备ID', user='用户名', psd='密码')

f={'1班':0,'2班':0,'3班':0}  # 用字典f存储各班男生已测人数
m={'1班':0,'2班':0,'3班':0}  # 用字典m存储各班女生已测人数

def receivedfunction():  # 定义回调函数，当收到消息时进行处理
	msg=mqttclient.message(topic="主题ID")  # 从主题中获取消息内容
	msg=msg.split(",")  # 对接收到的消息按逗号分割
	bj,xb=msg[0],msg[1]  # 获取消息中的班级和性别数据
	# 如果测量的是男生，则男生已测数增加1
	if xb=='男':
		f[bj]+=1
	# 否则说明测量的是女生，女生已测量数增加1
	else:
		m[bj]+=1
	oled.print("班级    男生    女生\n"  # 第一行显示标题
		+"1  "+str(f['1班'])+"  "+str(m['1班'])+"\n"  # 第二行显示1班测量情况
		+"2  "+str(f['2班'])+"  "+str(m['2班'])+"\n"  # 第三行显示2班测量情况
		+"3  "+str(f['3班'])+"  "+str(m['3班']))      # 第四行显示3班测量情况
mqttclient.received(topic="主题ID",callback=receivedfunction)  # 订阅主题
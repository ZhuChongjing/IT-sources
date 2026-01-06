import time  # 导入time模块
from educore import mqttclient,ultrasonic,oled,wifi,button  # 导入educore模块中的相关类

wifi.connect(ssid='网络名称', psd='密码')   # 连接Wi-Fi

# 连接MQTT服务器，输入MQTT服务器地址、MQTT服务器端口号、设备ID、用户名、密码
mqttclient.connect(server='MQTT服务器地址', port=1883,
                   client_id='设备ID', user='用户名', psd='密码')

sonic=ultrasonic(trig=1,echo=0)  # 连接超声波测距传感器
k1,k2=button(2),button(3)  # pin2和pin3分别连接按键k1和k2
H=200  # 定义超声波传感器的安装高度
height=0  # 初始化用于记录身高的变量
c="1班"  # 定义班级变量

while True:
	height=H-sonic.distance()  # 读取超声波传感器值，并计算出身高
	oled.print("身高:"+str(height)+"cm\n男生请按k1,女生请按k2")  # 显在显示屏显示身高数据，并提示通过k1和k2按键选择性别
	# 当按键 k1 按下时，将班级号、男生性别以及身高数据上传MQTT服务器
	if k1.status()==1:
		mqttclient.publish(topic='主题ID',content=c+",男,"+str(height))
	# 当按键 k2 按下时，将班级号、女生性别以及身高数据上传MQTT服务器
	if k2.status()==1:
		mqttclient.publish(topic='主题ID',content=c+",女,"+str(height))
	time.sleep(1)  # 暂停1s
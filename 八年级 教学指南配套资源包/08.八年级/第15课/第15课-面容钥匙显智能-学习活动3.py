from educore import wifi, mqttclient, webcamera, servo, oled  # 导入educore模块中的相关类
import ujson  # 导入ujson模块
import time  # 导入time模块


def receivedfunction():  # 定义函数
    msg = mqttclient.message(topic='主题ID')  # 获取来自于MQTT推送的消息
    if ujson.loads(msg)['status'] == 1:  # 识别到人脸库中的人脸
        open()  # 调用开锁函数

# 定义开锁函数，通过控制舵机转动开锁
def open():  # 定义函数
    servo(3).angle(value=180)  # 控制连接3号口的舵机，转到180°位置
    time.sleep(1)  # 等待1秒
    servo(3).angle(value=0)  # 控制连接3号口的舵机，转回起始位置


wifi.connect(ssid='网络名称', psd='密码')  # 连接Wi-Fi
# 连接MQTT服务器，输入MQTT服务器地址、MQTT服务器端口号、设备ID、用户名、密码
mqttclient.connect(server='MQTT服务器地址', port=1883,
                   client_id='设备ID', user='用户名', psd='密码')
# 绑定接收事件函数，当主题收到消息时，执行receivedfunction函数
mqttclient.received(topic='主题ID', callback=receivedfunction)

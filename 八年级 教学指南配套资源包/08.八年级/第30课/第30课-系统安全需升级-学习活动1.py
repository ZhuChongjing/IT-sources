from educore import wifi, mqttclient, webcamera, servo  # 导入educore模块中的相关类
import ujson  # 导入ujson模块
import time  # 导入time模块

# 定义开锁函数，通过控制舵机转动开锁
def open():  # 定义函数
    servo(3).angle(180)  # 控制连接3号口的舵机，转到180°位置
    time.sleep(1.5)  # 等待1.5s
    servo(3).angle(0)  # 控制连接3号口的舵机，转回起始位置

def receivedfunction():  # 定义函数
    msg = mqttclient.message(topic='主题ID') # 获取来自于MQTT服务器推送的消息
    status = ujson.loads(msg)['status']  # 获得人脸识别结果
    blink = ujson.loads(msg)['blink']  # 获得眨眼次数
    mouth = ujson.loads(msg)['mouth_open']  # 获得张嘴次数
    # 如果人脸识别成功且活体检测通过，则开锁
    if status == 1 and blink > 1 and mouth > 1:  # 识别到人脸库中的人脸
        open()  # 调用开锁函数

wifi.connect(ssid='网络名称', psd='密码')   # 连接Wi-Fi

# 连接MQTT服务器，输入MQTT服务器地址、MQTT服务器端口号、设备ID、用户名、密码
mqttclient.connect(server='MQTT服务器地址', port=1883,
                   client_id='设备ID', user='用户名', psd='密码')

mqttclient.received(topic='主题ID', callback=receivedfunction)  # 绑定接收事件函数，当主题收到消息时，执行receivedfunction函数

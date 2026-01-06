from educore import wifi, mqttclient, oled, time, servo  # 导入educore模块中的相关类

users = ['user1', 'psd1']  # 门锁用户名和密码在列表users中

def receivedfunction():   # 定义函数
    msg = mqttclient.message(topic='主题ID')  # 接收数据
    msgg = msg.split(",")  # 对接收到的消息按逗号进行分割

    # 如果可以被分割为三个字段则说明该消息符合要求，就可以解析出发送过来的用户名、密码和指令
    if len(msgg) == 3:
        user = msgg[0]
        psd = msgg[1]
        cmd = msgg[2]
        # 对用户名和密码进行认证
        if user == users[0] and psd == users[1]:
            # 在认证成功的情况下，如果收到open指令，就驱动舵机开锁
            if cmd == 'open':
                servo(3).angle(180)
                time.sleep(1.5)
                servo(3).angle(0)
        else:
            # 否则在显示屏上打印报错
            oled.print(" 账号或密码错误! ")

wifi.connect(ssid='网络名称',psd='密码')   # 连接Wi-Fi

# 连接MQTT服务器，输入MQTT服务器地址、MQTT服务器端口号、设备ID、用户名、密码
mqttclient.connect(server='MQTT服务器地址', port=1883,
                   client_id='设备ID', user='用户名', psd='密码')

mqttclient.received(topic='主题ID', callback=receivedfunction)  # 收到消息后执行定义函数


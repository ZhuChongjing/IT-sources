from educore import rfid, servo, time, oled # 导入educore模块中的相关类

sn_list = ["53152396","53152018"]  # 用列表存储电子标签编号

scan_rfid = rfid(sda=3, scl=2)  # 初始化并连接RFID读卡器

while True:
    rf = scan_rfid.scanning()  # 识别电子标签
    sn = str(rf.serial_number())  # 读取电子标签的编号
    if sn in sn_list:  # 判断获取的电子标签编号在列表中
        # 控制舵机转动，模拟实现开锁动作
        servo(6).angle(180)  # 控制连接6号口的舵机，转到180°位置
        time.sleep(1.5)   # 等待1.5秒
        servo(6).angle(0)  # 控制连接6号口的舵机，转回起始位置

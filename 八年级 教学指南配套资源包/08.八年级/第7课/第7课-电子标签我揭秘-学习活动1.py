from educore import rfid,oled #导入educore模块中的rfid和oled类

scan_rfid = rfid(sda=4,scl=5) #初始化并连接RFID读卡器

while True:
    rf=scan_rfid.scanning() #识别电子标签
    sn=rf.serial_number() #读取电子标签的编号
    oled.print(sn) #在显示屏显示内容

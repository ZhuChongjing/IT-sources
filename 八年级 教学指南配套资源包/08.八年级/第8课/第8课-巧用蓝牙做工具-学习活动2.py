from educore import hid, keycode, oled, accelerometer #导入educore模块的相关类

ble_hid = hid(name='mpy_hid')  # 定义蓝牙HID设备并命名为mpy_hid
acc = accelerometer(sda=None, scl=None, port=1)  # 初始化加速度传感器
while True: # 无限循环
    if ble_hid.isconnected():  # 如果设备成功连接
        oled.print('蓝牙设备已连接')# 在显示屏显示：蓝牙设备已连接
        if acc.shake():  # 加速度传感器检测到设备摇晃
            ble_hid.keyboard_send(keycode.SPACE)  # 向主机发送一个空格指令
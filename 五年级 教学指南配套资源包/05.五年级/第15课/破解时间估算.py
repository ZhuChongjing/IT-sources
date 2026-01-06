t = int(input("请输入密码每一位符号种类数："))

#获得1秒内计算机能够枚举的数据个数
import time
import datetime
start = time.time()
i = 0
while time.time() - start < 1:
    i = i + 1
end = time.time()
print("本机用时：", end - start, "秒, 一共能数数", i, "个")


#估算破解密码的时间
n = t ** 6
print("密码的字符组合共",n, "种")
sec=int( n / i)
minu =round( sec / 60,2)
hour =round( minu / 60,2)
print("用枚举法破解需要",sec, "秒",",相当于",hour, "小时")

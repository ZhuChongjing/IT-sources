import time
import datetime
start = time.time()
i = 0
while time.time() - start < 1:
    i = i + 1
    print(i)
end = time.time()
print("开始时间：", datetime.datetime.fromtimestamp(start))
print("结束时间：", datetime.datetime.fromtimestamp(end))
print("经历时间：", end - start, "秒, 共数数", i, "个")

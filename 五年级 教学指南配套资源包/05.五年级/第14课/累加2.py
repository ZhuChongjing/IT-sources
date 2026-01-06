import time
def fun1(n):
    s=0
    for i in range(n+1):
        s=s+i
    return s
def fun2(n):
    return (1+n)*n/2
n,m = map(int,input('输入n,m，表示从1累加到n,执行m次： ').split(','))
print(f'从1累加到{n}，执行{m}次，用不同方法需要的时间为：')
for index,fun in enumerate([fun1,fun2]):
    start = time.time_ns()
    for i in range(m):
        fun(n)
    end = time.time_ns()
    print(f'算法{index+1} : {end - start}纳秒')

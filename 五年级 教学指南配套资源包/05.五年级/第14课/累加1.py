import time
def fun1():
    return 1+2+3+4+5+6+7+8+9+10+11+12+13+14+15+16+17+18+19+20+21+22+23+24+25+26+27+28+29+30+31+32+33+34+35+36+37+38+39+40+41+42+43+44+45+46+47+48+49+50
def fun2():
    return (1+50)*50/2
m = int(input('输入m，表示从1累加到50,执行m次： '))
print(f'从1累加到50，执行{m}次，用不同方法需要的时间为：')
for index,fun in enumerate([fun1,fun2]):
    start = time.time_ns()
    for i in range(m):
        fun()
    end = time.time_ns()
    print(f'算法{index+1} : {end - start}纳秒')

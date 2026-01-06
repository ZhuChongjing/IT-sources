n = int(input("请输入传球次数n:"))
# 第一次传球，传给a的可能性为0种，传给b和c都只有1种
step=[0,1,1]
# 循环指定的传球次数，计算可能的次数
for i in range(1, n):
    pre_a,pre_b,pre_c=step
    a = pre_b + pre_c
    b = pre_a + pre_c
    c = pre_a + pre_b
    step = [a,b,c]
#输出结果    
print(f"第{n}次传球到球员A手中的可能性有：{step[0]} 种")

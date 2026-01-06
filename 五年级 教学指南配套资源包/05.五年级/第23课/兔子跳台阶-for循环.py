n=int(input("请输入要计算的台阶数："))
f=[1,2]
for i in range(2,n):
  f.append(f[i-1]+f[i-2])
  print(f)

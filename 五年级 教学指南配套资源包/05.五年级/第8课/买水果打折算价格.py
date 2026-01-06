a=float(input('输入苹果的质量：'))
b=float(input('输入香蕉的质量：'))
if (a>4):
    c=a*8.5*0.9
else:
    c=a*8.5

if(b>4):
    d=b*12.6*0.9
else:
    d=b*12.6
e=c+d;
print('总金额是：',e)

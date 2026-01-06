import time
from fractions import Fraction
start = time.time()
n ,r1 ,r2 = 8 , 0, 0
for i in range ( n ) : 
    nu , f = (-1)**i , 2*i+1
    de1 = f * pow(5,f)                             
    de2 = f * pow(239,f)                           
    item1 = Fraction(nu,de1)
    item2 = Fraction(nu,de2)
    r1 = r1 + item1
    r2 = r2 + item2
r = 16 * r1 - 4 * r2
print ( float ( r ) )
end = time.time()
print(f'用时: {end - start} 秒')

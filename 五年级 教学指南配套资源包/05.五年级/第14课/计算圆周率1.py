import time
from fractions import Fraction
start = time.time()
n , r = 50000 , 0
for i in range ( n ):
    nu = (-1)**i   
    de = 2*i + 1    
    item = Fraction(nu,de)
    r = r + item
print(float( 4*r ))
end = time.time()
print(f'用时: {end - start} 秒')

lb = [67, 156, 72, 99, 336, 168, 108, 27] 
def mppx(lb):  
    n = len(lb)  
    for i in range(n):  
        for j in range(0, n-i-1):  
            if lb[j] > lb[j+1]:  
                ls=lb[j]
                lb[j]= lb[j+1]
                lb[j+1]=ls
            print(f"第{i+1}轮遍历: {lb}")  
    return lb  
 
print("排序前数据:", lb)  
pxlb = mppx(lb)  
print("排序后数据:", pxlb)

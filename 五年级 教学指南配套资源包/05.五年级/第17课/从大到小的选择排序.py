lb = [64, 25, 12, 22, 11, 90, 88, 77, 55, 33]
n = len(lb)
i = 0  
while i < n - 1:
    max = i      
    j = i + 1  
    while j < n: 
        if lb[j] > lb[max]:  
            max = j  
        j=j+1  
    if max != i:  
        lb[i], lb[max] = lb[max], lb[i]  
    i=i+1         
print("排序后的数:",lb)


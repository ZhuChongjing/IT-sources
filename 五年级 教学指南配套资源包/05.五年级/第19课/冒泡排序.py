data = [65,3,25,129,311,93,88,156, 72,29, 336, 168, 108, 27]
print('排序前数据：',data)
n= len(data)  
i=0  
# 使用while循环  
while i <n-1:  
    # 每一轮比较n-1次
    j=i
    while j<n-1:  
        # 如果前一个元素大于后一个元素，则交换它们  
        if data[j] > data[j + 1]:  
            data[j], data[j + 1] = data[j + 1], data[j]
        j=j+1
    # 每一轮排序后，最大数都会冒泡到最右边，下一轮不需要再比较最后一个数  
    print(f"第{i+1}轮遍历: {data}")
    i=i+1
  
# 输出排序后的数据  
print('排序后数据：',data)

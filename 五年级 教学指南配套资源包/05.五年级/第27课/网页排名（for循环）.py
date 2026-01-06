#用双循环结构实现网页排名
pages = 'ABCD'
links = ['CD','ACD','B','ABC']
result=[0,0,0,0]
for index,link in enumerate(links):
    for i in range(4):
        if pages[i] in link:
           result[i] = result[i]+1
print(result)
most1= result.index(max(result))  
most2= chr(most1+ ord('A')) 
print("被链接次数最多的网页是：" + most2)

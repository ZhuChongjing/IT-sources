# 记录网页的链接情况，用二维列表表示
page=[["C", "D"],          # A网页的链接情况
      ["A", "C", "D"],     # B网页的链接情况
      ["B"],               # C网页的链接情况
      ["A", "B", "C"]]     # D网页的链接情况
# 用一个列表记录每个网页被其他网页链接的数量
links = [0, 0, 0, 0]
# 选定一个起点，这里从A网页开始
wangy=0
# 用while循环逐个查看每个网页
while wangy < len(links):       
     linked=page[wangy]        # 获取当前网页被链接情况
    # 统计当前被其他网页链接的数量
     if "A" in linked:
        links[0]=links[0]+1
     if "B" in linked:
        links[1]=links[1]+ 1
     if "C" in linked:
        links[2]=links[2]+1
     if "D" in linked:
        links[3]=links[3]+1
      # 移动到下一个网页
     wangy=wangy+1
# 输出计数结果，方便检查
print(links)
# 找出被链接次数最多的网页索引
most1= links.index(max(links))  
# 将索引转换为对应的字母
most2= chr(most1+ ord('A')) 
# 输出结果
print("被链接次数最多的网页是：" + most2)  

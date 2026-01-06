#列举所有可能性，然后过滤掉A传A、B传B、C传C，留下以A开始且以A结尾的
import itertools
n = int(input("请输入传球次数n:"))
#列举所有可能
data = itertools.product('ABC',repeat=n+1)
data = map(''.join, data)
#过滤不符合要求的
result=[]
for item in data:
    if item[0]!='A' :continue
    if item[-1]!='A':continue
    if 'AA' in item :continue
    if 'BB' in item :continue
    if 'CC' in item :continue
    result.append(item)
#输出结果
print(f"第{n}次传球到球员A手中的可能性有：{len(result)} 种")


nl = int(input('请输入乘车人的年龄：'))
if  nl>=14: 
    print(nl, '岁，请购买全价票')
elif  6<=nl<14: 
    print(nl, '岁，请购买儿童优惠票')
else:
    print(nl, '岁，由持票成年人免费携带')

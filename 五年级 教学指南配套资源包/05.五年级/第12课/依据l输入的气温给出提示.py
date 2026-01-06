temperature =float(input('请输入气温:'))
if  temperature < 15:
    print('今天有点冷，要穿厚一些的衣服')
elif  15 <= temperature <= 30:
    print('今天气候宜人，适合穿春秋装')
else:
    print('今天有点热，要穿薄一些的衣服并适当防晒')

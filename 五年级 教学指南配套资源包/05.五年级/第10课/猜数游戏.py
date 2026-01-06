目标数=58
while True:
   n=int(input('猜一个整数：'))
   if n < 目标数:
      print('猜小了！请继续。')
   elif n > 目标数:
      print('猜大了！请继续。')
   else:
      print('恭喜，猜对了！')
      break; 

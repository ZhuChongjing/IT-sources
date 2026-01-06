def calculate_bmi(weight, height):  
    bmi = weight/(height**2)  
    return bmi  
  
# 计算BMI指数  
weight = float(input("请输入您的体重（千克）："))  
height = float(input("请输入您的身高（米）："))  
bmi = calculate_bmi(weight, height) 
print("您的BMI指数为：",bmi)  
  
# 解读BMI指数  
if bmi < 18.5:  
    print("您的体重过轻")  
elif 18.5 <= bmi < 24:  
    print("您的体重正常")  
elif 24 <= bmi < 28:  
    print("您的体重过重")  
else:  
    print("您的体重属于肥胖")

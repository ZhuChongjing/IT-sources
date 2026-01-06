def main():
    print ("请输入定速巡航的速度：")
    speed = int(input())
    print ("定速巡航的速度是",speed,"km/h")
    while 1:
        print("当前车速是？")
        nowspeed = int(input())
        if nowspeed > speed:
            print("当前车速",nowspeed,"km/h,减速")
        elif nowspeed < speed:
            print("当前车速",nowspeed,"km/h,加速")
        else:
            print("当前车速",nowspeed,"km/h,保持速度")
        
    
# 增加调用main()函数
if __name__ == '__main__':
    main()

import turtle
from PIL import Image, ImageTk, ImageOps

# 设置窗口
screen = turtle.Screen()
screen.title("汽车画六边形案例")

# 加载并旋转图像
original_image = Image.open("car.png").convert("RGBA")

# 创建一个turtle对象
car = turtle.Turtle()
car.speed(0.6)

# 设置初始位置和方向
car.penup()
car.goto(0, 0)
car.pendown()

# 定义绘制六边形的函数
def draw_hexagon(side_length):
    for _ in range(6):
        rotate_car_image(car.heading())
        car.forward(side_length)
        car.right(60)

# 定义旋转图像的函数
def rotate_car_image(angle):
    # 扩展边界并旋转图像
    expanded_image = ImageOps.expand(original_image, border=10, fill=(0, 0, 0, 0))
    rotated_image = expanded_image.rotate(angle, resample=Image.BICUBIC, expand=True)  # 将负角度改为正角度
    
    # 裁剪掉可能的黑边
    bbox = rotated_image.getbbox()
    rotated_image = rotated_image.crop(bbox)

    rotated_image.save("rotated_car.gif")
    screen.register_shape("rotated_car.gif")
    car.shape("rotated_car.gif")

# 绘制一个六边形，边长为100
draw_hexagon(100)

# 保持窗口打开，直到用户点击
turtle.done()

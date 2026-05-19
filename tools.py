#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
工具函数模块 - 提供天气查询和邮件发送功能

这个模块包含 Agent 可以调用的外部工具函数：
1. get_weather: 查询指定城市的天气信息
2. send_email: 发送邮件

工具函数的设计原则：
- 输入参数应该简单明确
- 返回值应该是字符串格式（方便 Agent 理解和回复）
- 需要处理异常情况，返回友好的错误信息
"""

import os
import requests  # 用于发送 HTTP 请求
import smtplib   # 用于发送邮件
from email.mime.text import MIMEText  # 邮件文本内容
from email.mime.multipart import MIMEMultipart  # 多部分邮件
from dotenv import load_dotenv  # 加载环境变量

# 加载环境变量配置
# 优先级：.env.local > .env > 系统环境变量
# .env.local 包含本地开发环境的敏感配置（不提交到版本控制）
# .env 包含默认配置（可以提交到版本控制）
load_dotenv('.env.local', override=True)
load_dotenv('.env', override=False)

# 从环境变量中读取配置
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")  # 天气 API Key
SMTP_USERNAME = os.getenv("SMTP_USERNAME")              # 邮箱用户名
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")              # 邮箱密码/应用密码
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com") # SMTP 服务器地址
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))            # SMTP 服务器端口


def get_weather(city: str) -> str:
    """
    查询指定城市的天气信息
    
    使用 OpenWeatherMap API 获取实时天气数据。
    
    参数：
    - city: 城市名称（支持中文或英文，例如：'北京' 或 'Beijing'）
    
    返回：
    - str: 格式化的天气信息字符串，包含天气状况、温度、体感温度、湿度、风速
    
    使用示例：
    >>> get_weather("Beijing")
    "🌤️ Beijing 的天气信息：\n天气状况：晴\n当前温度：25°C\n体感温度：23°C\n湿度：45%\n风速：2.5 m/s"
    """
    # 检查 API Key 是否配置
    if not OPENWEATHER_API_KEY:
        return "错误：未配置 OpenWeather API Key，请在 .env 文件中设置 OPENWEATHER_API_KEY"
    
    # OpenWeatherMap API 基础URL
    base_url = "http://api.openweathermap.org/data/2.5/weather"
    
    # 请求参数
    params = {
        "q": city,               # 城市名称
        "appid": OPENWEATHER_API_KEY,  # API Key
        "units": "metric",       # 单位：metric 表示摄氏度
        "lang": "zh_cn"         # 语言：中文
    }
    
    try:
        # 发送 GET 请求
        response = requests.get(base_url, params=params)
        response.raise_for_status()  # 如果响应状态码不是 200，抛出异常
        
        # 解析 JSON 响应
        data = response.json()
        
        # 检查 API 返回的状态码
        if data.get("cod") != 200:
            return f"错误：无法查询到城市 '{city}' 的天气信息，请检查城市名称是否正确"
        
        # 提取天气信息
        weather = data["weather"][0]["description"]  # 天气状况描述
        temp = data["main"]["temp"]                  # 当前温度
        feels_like = data["main"]["feels_like"]      # 体感温度
        humidity = data["main"]["humidity"]          # 湿度
        wind_speed = data["wind"]["speed"]           # 风速
        
        # 格式化输出结果
        return (f"🌤️ {city} 的天气信息：\n"
                f"天气状况：{weather}\n"
                f"当前温度：{temp}°C\n"
                f"体感温度：{feels_like}°C\n"
                f"湿度：{humidity}%\n"
                f"风速：{wind_speed} m/s")
    
    except requests.exceptions.RequestException as e:
        # 处理网络请求异常
        return f"查询天气时发生错误：{str(e)}"


def send_email(to_email: str, subject: str, body: str) -> str:
    """
    发送邮件
    
    使用 SMTP 协议发送邮件，支持 HTML 格式。
    
    参数：
    - to_email: 收件人邮箱地址（字符串）
    - subject: 邮件主题（字符串）
    - body: 邮件正文内容（字符串）
    
    返回：
    - str: 发送结果（成功或失败信息）
    
    使用示例：
    >>> send_email("test@example.com", "会议通知", "明天下午3点开会")
    "✅ 邮件已成功发送到 test@example.com"
    
    配置说明：
    - 默认使用 Gmail SMTP 服务器
    - 对于 Gmail，需要开启 2FA 并创建 App Password
    - 其他邮箱请修改 SMTP_SERVER 和 SMTP_PORT
    """
    # 检查邮箱配置是否完整
    if not SMTP_USERNAME or not SMTP_PASSWORD:
        return "错误：未配置邮箱账号信息，请在 .env 文件中设置 SMTP_USERNAME 和 SMTP_PASSWORD"
    
    try:
        # 创建邮件对象
        msg = MIMEMultipart()
        msg['From'] = SMTP_USERNAME   # 发件人地址
        msg['To'] = to_email          # 收件人地址
        msg['Subject'] = subject      # 邮件主题
        
        # 添加邮件正文（支持中文）
        msg.attach(MIMEText(body, 'plain', 'utf-8'))
        
        # 连接 SMTP 服务器并发送邮件
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()  # 启用 TLS 加密（安全连接）
            server.login(SMTP_USERNAME, SMTP_PASSWORD)  # 登录邮箱
            text = msg.as_string()  # 将邮件对象转换为字符串
            server.sendmail(SMTP_USERNAME, to_email, text)  # 发送邮件
        
        # 返回成功信息
        return f"✅ 邮件已成功发送到 {to_email}"
    
    except Exception as e:
        # 处理发送异常（包括认证失败、网络错误等）
        return f"发送邮件时发生错误：{str(e)}"

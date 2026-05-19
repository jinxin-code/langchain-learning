# LangChain Weather & Email Agent

一个基于 LangChain 构建的智能助手，可以帮助用户查询天气和发送邮件。

## ✨ 功能特性

- **天气查询**：使用 OpenWeather API 查询全球任意城市的实时天气信息
- **邮件发送**：通过 SMTP 协议发送邮件，支持自定义收件人、主题和正文

## 🛠️ 技术栈

- **LangChain** - AI Agent 框架
- **LangGraph** - 工作流编排
- **OpenAI API** - 大语言模型
- **OpenWeather API** - 天气数据
- **SMTP** - 邮件发送

## 📁 项目结构

```
├── .env.example      # 环境变量配置模板（提交到 Git）
├── .env.local        # 本地开发配置（不提交到 Git，包含敏感信息）
├── .gitignore        # Git 忽略文件配置
├── tools.py          # 工具函数（天气查询、邮件发送）
├── main.py           # 主 Agent 代码
├── test_agent.py     # 测试脚本
├── SETUP.md          # 环境配置详细指南
└── venv/             # Python 虚拟环境
```

## 🚀 快速开始

### 1. 安装依赖

```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install langchain langchain_openai python-dotenv requests
```

### 2. 配置环境变量

编辑 `.env` 文件，填入你的 API Key：

```ini
# OpenAI API Key
OPENAI_API_KEY=your_openai_api_key_here

# OpenWeather API Key (可在 https://openweathermap.org/ 免费获取)
OPENWEATHER_API_KEY=your_openweather_api_key_here

# 邮件配置（以 Gmail 为例）
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_email_password_or_app_password
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
```

### 3. 运行 Agent

```bash
python main.py
```

## 💡 使用示例

```
🤖 你好！我是你的智能助手，可以帮你查询天气和发送邮件。
请输入你的请求（输入 'exit' 或 'quit' 退出）：

你：北京今天天气怎么样？
🤖 助手：🌤️ 北京 的天气信息：
天气状况：晴
当前温度：25°C
体感温度：23°C
湿度：45%
风速：2.5 m/s

你：给 test@example.com 发送邮件，主题是会议通知，内容是明天下午3点开会
🤖 助手：✅ 邮件已成功发送到 test@example.com

你：exit
👋 再见！
```

## 🧩 工具说明

### 1. 天气查询工具

**名称**: `get_weather`

**功能**: 查询指定城市的天气信息

**参数**: 城市名称（中文或英文）

**示例**: 
- "北京"
- "Shanghai"
- "New York"

### 2. 邮件发送工具

**名称**: `send_email`

**功能**: 发送邮件

**参数**: 收件人邮箱,主题,正文（用逗号分隔）

**示例**:
- "example@email.com,会议通知,明天下午3点开会"

## 📝 API Key 获取指南

1. **OpenAI API Key**: 登录 [OpenAI Platform](https://platform.openai.com/) 获取
2. **OpenWeather API Key**: 登录 [OpenWeatherMap](https://openweathermap.org/api) 免费注册获取
3. **邮箱密码**: 对于 Gmail，请使用 [App Password](https://myaccount.google.com/apppasswords)

## 📄 License

MIT License
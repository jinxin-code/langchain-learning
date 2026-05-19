# 环境配置指南

本文档详细说明如何安全地配置项目所需的环境变量。

## 🔒 安全配置方案

本项目采用**多层环境变量配置**方案，确保 API Key 等敏感信息的安全性。

### 配置文件优先级

```
.env.local > .env > 系统环境变量
```

- **.env.local**: 本地开发环境配置（包含敏感信息，不提交到版本控制）
- **.env**: 默认配置（可以提交到版本控制）
- **系统环境变量**: 操作系统级别的环境变量

## 📝 配置步骤

### 1. 复制配置模板

```bash
# 复制模板文件
cp .env.example .env.local
```

### 2. 填写 API Key

编辑 `.env.local` 文件，填入你的实际 API Key：

```ini
# OpenAI API Key
OPENAI_API_KEY=sk-proj-abc123...

# OpenWeather API Key
OPENWEATHER_API_KEY=1234567890abcdef

# 邮件配置
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
```

### 3. 验证配置

```bash
# 测试配置是否正确
python -c "from dotenv import load_dotenv; load_dotenv('.env.local'); import os; print('OPENAI_API_KEY:', os.getenv('OPENAI_API_KEY')[:10] + '...')"
```

## 🔑 API Key 获取指南

### OpenAI API Key

1. 访问 [OpenAI Platform](https://platform.openai.com/)
2. 登录账号
3. 进入 API Keys 页面：https://platform.openai.com/api-keys
4. 点击 "Create new secret key"
5. 复制生成的 API Key（只显示一次，请妥善保存）

**注意事项**：
- API Key 格式：`sk-proj-...`
- 建议为不同项目创建不同的 API Key
- 定期轮换 API Key 以提高安全性

### OpenWeather API Key

1. 访问 [OpenWeatherMap](https://openweathermap.org/)
2. 注册账号（免费）
3. 进入 API Keys 页面：https://openweathermap.org/api
4. 复制生成的 API Key

**注意事项**：
- 免费版每天可调用 1000 次
- API Key 生成后可能需要 10-30 分钟生效

### Gmail App Password

由于 Gmail 的安全策略，需要使用应用专用密码：

1. 开启两步验证（2FA）
2. 访问 Google 账户安全设置
3. 进入应用专用密码页面：https://myaccount.google.com/apppasswords
4. 选择"邮件"和"其他（自定义名称）"
5. 输入名称（如 "LangChain Agent"）
6. 点击"生成"，复制 16 位密码

**注意事项**：
- App Password 只显示一次，请妥善保存
- 如果忘记，需要重新生成
- 其他邮箱（如 Outlook、QQ邮箱）请使用对应的 SMTP 配置

## 🛡️ 安全最佳实践

### 开发环境

```bash
# ✅ 推荐：使用 .env.local
cp .env.example .env.local
# 编辑 .env.local，填入真实的 API Key

# ❌ 不推荐：直接编辑 .env
# .env 可能被意外提交到版本控制
```

### 生产环境

```bash
# ✅ 推荐：使用系统环境变量
export OPENAI_API_KEY="your_api_key"
export OPENWEATHER_API_KEY="your_api_key"

# 或使用云平台的密钥管理服务
# - AWS Secrets Manager
# - Google Secret Manager
# - Azure Key Vault
```

### 团队协作

```bash
# ✅ 推荐：每个开发者使用自己的 .env.local
# .env.example 提交到 Git，作为配置模板
# .env.local 不提交到 Git（已在 .gitignore 中）

# ❌ 不推荐：共享 .env 文件
# 容易导致 API Key 泄露
```

## 🔍 配置验证

### 检查环境变量加载

```python
import os
from dotenv import load_dotenv

load_dotenv('.env.local', override=True)

# 检查关键配置
configs = [
    'OPENAI_API_KEY',
    'OPENWEATHER_API_KEY',
    'SMTP_USERNAME',
    'SMTP_PASSWORD'
]

for config in configs:
    value = os.getenv(config)
    if value:
        print(f"✅ {config}: {value[:10]}...")
    else:
        print(f"❌ {config}: 未配置")
```

### 测试工具函数

```bash
# 测试天气查询
python -c "from tools import get_weather; print(get_weather('Beijing'))"

# 测试邮件发送（使用测试邮箱）
python -c "from tools import send_email; print(send_email('test@example.com', '测试', '这是一封测试邮件'))"
```

## 📊 配置文件说明

### .env.example

**用途**：配置模板，提交到版本控制

**内容**：所有需要配置的环境变量，使用占位符

**示例**：
```ini
OPENAI_API_KEY=your_openai_api_key_here
OPENWEATHER_API_KEY=your_openweather_api_key_here
```

### .env.local

**用途**：本地开发配置，不提交到版本控制

**内容**：真实的 API Key 和敏感信息

**示例**：
```ini
OPENAI_API_KEY=sk-proj-abc123...
OPENWEATHER_API_KEY=1234567890abcdef
```

### .env

**用途**：默认配置，可以提交到版本控制

**内容**：非敏感的默认配置

**示例**：
```ini
OPENAI_MODEL=gpt-4
TEMPERATURE=0
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
```

## 🚨 常见问题

### Q1: 为什么我的 API Key 不生效？

**A**: 检查以下几点：
1. 确认 `.env.local` 文件存在且内容正确
2. 确认没有多余的空格或引号
3. 确认文件编码为 UTF-8
4. 尝试重启 Python 进程

### Q2: 如何在 Docker 中使用？

**A**: 使用 Docker 的环境变量功能：

```dockerfile
# Dockerfile
FROM python:3.11
COPY .env.example /app/.env.example
# 不复制 .env.local
```

```bash
# docker-compose.yml
version: '3.8'
services:
  app:
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - OPENWEATHER_API_KEY=${OPENWEATHER_API_KEY}
```

### Q3: 如何在 CI/CD 中使用？

**A**: 使用 CI/CD 平台的密钥管理功能：

```yaml
# GitHub Actions 示例
env:
  OPENAI_API_KEY: ${{ secrets.OPENAI_API_KEY }}
  OPENWEATHER_API_KEY: ${{ secrets.OPENWEATHER_API_KEY }}
```

### Q4: 如何轮换 API Key？

**A**:
1. 在对应平台生成新的 API Key
2. 更新 `.env.local` 文件
3. 重启应用
4. （可选）删除旧的 API Key

## 📚 参考资源

- [python-dotenv 文档](https://github.com/theskumar/python-dotenv)
- [OpenAI API 文档](https://platform.openai.com/docs)
- [OpenWeather API 文档](https://openweathermap.org/api)
- [Gmail SMTP 配置](https://support.google.com/mail/answer/7126229)

## 🆘 需要帮助？

如果遇到配置问题，请检查：
1. `.gitignore` 是否正确配置
2. `.env.local` 是否存在且格式正确
3. API Key 是否有效且有足够的配额
4. 网络连接是否正常
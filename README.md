# 📰 每日热点新闻

每日自动抓取热点新闻、生成 AI 摘要、发送邮件推送。

## 功能特点

- **多类别新闻**：科技/AI、财经/金融、社会/热点、成都本地
- **AI 摘要**：使用通义千问自动生成新闻摘要
- **邮件推送**：每天早上 8:00 自动发送邮件
- **GitHub Actions**：无需服务器，完全自动化

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/your-username/daily-news.git
cd daily-news
```

### 2. 本地测试

```bash
# 安装依赖
pip install -r requirements.txt

# 设置环境变量
export QWEN_API_KEY="your-qwen-api-key"
export EMAIL_TO="your-email@example.com"
export SMTP_SERVER="smtp.qq.com"
export SMTP_PORT="465"
export SMTP_USER="your-email@qq.com"
export SMTP_PASS="your-smtp-password"

# 运行
python src/main.py
```

### 3. GitHub Actions 部署

在 GitHub 仓库设置中添加以下 Secrets：

| Secret | 说明 | 示例 |
|--------|------|------|
| `QWEN_API_KEY` | 通义千问 API Key | `sk-xxxx` |
| `EMAIL_TO` | 收件人邮箱 | `user@qq.com` |
| `SMTP_SERVER` | SMTP 服务器 | `smtp.qq.com` |
| `SMTP_PORT` | SMTP 端口 | `465` |
| `SMTP_USER` | SMTP 用户名 | `user@qq.com` |
| `SMTP_PASS` | SMTP 密码/授权码 | `xxxxxxxx` |

## 获取 API Key

### 通义千问 API Key

1. 访问 [阿里云百炼](https://dashscope.console.aliyun.com/)
2. 开通 DashScope 服务
3. 创建 API Key

### SMTP 配置

#### QQ 邮箱
1. 登录 QQ 邮箱 → 设置 → 账户
2. 开启 POP3/SMTP 服务
3. 生成授权码（用作 SMTP_PASS）
4. SMTP 服务器：`smtp.qq.com`，端口：`465`

#### 163 邮箱
1. 登录 163 邮箱 → 设置 → POP3/SMTP/IMAP
2. 开启 SMTP 服务
3. 获取授权码
4. SMTP 服务器：`smtp.163.com`，端口：`465`

## 项目结构

```
daily-news/
├── .github/workflows/
│   └── daily-news.yml    # GitHub Actions 配置
├── src/
│   ├── fetchers/         # 新闻抓取模块
│   │   ├── tech_ai.py    # 科技/AI 新闻
│   │   ├── finance.py    # 财经新闻
│   │   ├── society.py    # 社会热点
│   │   └── chengdu.py    # 成都本地
│   ├── ai/
│   │   └── summarizer.py # AI 摘要生成
│   ├── generator/
│   │   └── html_builder.py # HTML 生成
│   ├── email/
│   │   └── sender.py     # 邮件发送
│   └── main.py           # 主程序
├── templates/
│   └── news_email.html   # 邮件模板
├── config.py             # 配置文件
└── requirements.txt      # 依赖
```

## 自定义配置

修改 `config.py` 可以：

- 调整新闻类别和数量
- 更换新闻源
- 自定义邮件主题
- 调整 AI 模型参数

## 手动触发

在 GitHub Actions 页面点击 "Run workflow" 可以手动触发执行。

## License

MIT License

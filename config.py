"""每日热点新闻配置文件。"""
from datetime import datetime

# 新闻类别配置
NEWS_CATEGORIES = [
    {
        "name": "科技/AI",
        "key": "tech_ai",
        "limit": 10,
        "color": "#3B82F6",  # 蓝色
        "icon": "💻",
    },
    {
        "name": "财经/金融",
        "key": "finance",
        "limit": 10,
        "color": "#10B981",  # 绿色
        "icon": "📊",
    },
    {
        "name": "社会/热点",
        "key": "society",
        "limit": 10,
        "color": "#F59E0B",  # 橙色
        "icon": "🔥",
    },
    {
        "name": "成都本地",
        "key": "chengdu",
        "limit": 10,
        "color": "#EF4444",  # 红色
        "icon": "🐼",
    },
]

# AI 配置
AI_CONFIG = {
    "provider": "qwen",
    "model": "qwen-turbo",
    "max_tokens": 150,
    "temperature": 0.7,
}

# 邮件配置
EMAIL_CONFIG = {
    "subject": f"【每日热点】{datetime.now().strftime('%Y-%m-%d')} 新闻早报",
    "from_name": "每日热点新闻",
}

# 新闻源配置
NEWS_SOURCES = {
    "tech_ai": [
        {
            "name": "36氪",
            "type": "rss",
            "url": "https://36kr.com/feed",
            "priority": 1,
        },
        {
            "name": "虎嗅",
            "type": "rss",
            "url": "https://www.huxiu.com/rss/0.xml",
            "priority": 2,
        },
        {
            "name": "极客公园",
            "type": "rss",
            "url": "https://www.geekpark.net/rss",
            "priority": 3,
        },
    ],
    "finance": [
        {
            "name": "新浪财经",
            "type": "rss",
            "url": "https://finance.sina.com.cn/7x24/",
            "priority": 1,
        },
        {
            "name": "东方财富",
            "type": "rss",
            "url": "https://www.eastmoney.com/",
            "priority": 2,
        },
    ],
    "society": [
        {
            "name": "微博热搜",
            "type": "api",
            "url": "https://weibo.com/ajax/side/hotSearch",
            "priority": 1,
        },
        {
            "name": "百度热搜",
            "type": "api",
            "url": "https://top.baidu.com/board?tab=realtime",
            "priority": 2,
        },
    ],
    "chengdu": [
        {
            "name": "红星新闻",
            "type": "rss",
            "url": "https://www.chengdu.cn/rss",
            "priority": 1,
        },
        {
            "name": "成都发布",
            "type": "rss",
            "url": "https://www.cdgz.gov.cn/rss",
            "priority": 2,
        },
    ],
}

# 请求配置
REQUEST_CONFIG = {
    "timeout": 10,
    "retry": 3,
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
}

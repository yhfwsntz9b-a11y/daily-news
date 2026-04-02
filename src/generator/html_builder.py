"""生成邮件 HTML 页面。"""
import logging
from datetime import datetime
from typing import List, Dict, Any

from jinja2 import Template

from config import NEWS_CATEGORIES

logger = logging.getLogger(__name__)


class HTMLBuilder:
    """邮件 HTML 生成器。"""

    def __init__(self):
        """初始化 HTML 生成器。"""
        self.template = self._get_template()

    def build(self, news_data: Dict[str, List[Any]]) -> str:
        """生成完整的 HTML 页面。

        Args:
            news_data: 按类别分组的新闻数据。

        Returns:
            HTML 字符串。
        """
        # 准备模板数据
        template_data = {
            "date": datetime.now().strftime("%Y年%m月%d日"),
            "weekday": self._get_weekday(),
            "categories": [],
            "total_count": 0,
        }

        for category in NEWS_CATEGORIES:
            key = category["key"]
            items = news_data.get(key, [])

            # 转换新闻数据
            news_items = []
            for item in items:
                if hasattr(item, "to_dict"):
                    news_items.append(item.to_dict())
                else:
                    news_items.append(item)

            category_data = {
                "name": category["name"],
                "icon": category["icon"],
                "color": category["color"],
                "count": len(news_items),
                "items": news_items,
            }
            template_data["categories"].append(category_data)
            template_data["total_count"] += len(news_items)

        # 渲染模板
        html = self.template.render(**template_data)
        logger.info(f"生成 HTML 页面，共 {template_data['total_count']} 条新闻")
        return html

    def _get_template(self) -> Template:
        """获取邮件 HTML 模板。

        Returns:
            Jinja2 模板对象。
        """
        template_str = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>每日热点新闻 - {{ date }}</title>
</head>
<body style="margin: 0; padding: 0; background-color: #f5f5f5; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;">
    <div style="max-width: 680px; margin: 0 auto; padding: 20px;">

        <!-- 头部 -->
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); border-radius: 12px; padding: 30px; text-align: center; margin-bottom: 20px;">
            <h1 style="color: white; margin: 0 0 10px 0; font-size: 28px; font-weight: 600;">📰 每日热点新闻</h1>
            <p style="color: rgba(255,255,255,0.9); margin: 0; font-size: 16px;">{{ date }} {{ weekday }} · 共 {{ total_count }} 条新闻</p>
        </div>

        <!-- 新闻分类 -->
        {% for category in categories %}
        <div style="margin-bottom: 20px;">
            <!-- 分类标题 -->
            <div style="display: flex; align-items: center; margin-bottom: 12px;">
                <span style="font-size: 20px; margin-right: 8px;">{{ category.icon }}</span>
                <h2 style="margin: 0; font-size: 18px; font-weight: 600; color: #333;">{{ category.name }}</h2>
                <span style="margin-left: 8px; padding: 2px 8px; background-color: {{ category.color }}; color: white; border-radius: 10px; font-size: 12px;">{{ category.count }}条</span>
            </div>

            <!-- 新闻卡片 -->
            {% for item in category.items %}
            <div style="background-color: white; border-radius: 8px; padding: 16px; margin-bottom: 10px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); border-left: 3px solid {{ category.color }};">
                <h3 style="margin: 0 0 8px 0; font-size: 15px; font-weight: 500; color: #333; line-height: 1.4;">
                    <a href="{{ item.url }}" style="color: #333; text-decoration: none;">{{ item.title }}</a>
                </h3>
                {% if item.summary %}
                <p style="margin: 0 0 10px 0; font-size: 13px; color: #666; line-height: 1.6;">{{ item.summary }}</p>
                {% endif %}
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <span style="font-size: 12px; color: #999;">来源：{{ item.source }}</span>
                    <a href="{{ item.url }}" style="font-size: 12px; color: {{ category.color }}; text-decoration: none;">阅读原文 →</a>
                </div>
            </div>
            {% endfor %}
        </div>
        {% endfor %}

        <!-- 底部 -->
        <div style="text-align: center; padding: 20px; color: #999; font-size: 12px;">
            <p style="margin: 0 0 5px 0;">由 AI 自动生成摘要 · 每日早 8:00 推送</p>
            <p style="margin: 0;">© 2024 每日热点新闻</p>
        </div>

    </div>
</body>
</html>"""
        return Template(template_str)

    def _get_weekday(self) -> str:
        """获取星期几。

        Returns:
            星期几字符串。
        """
        weekdays = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
        return weekdays[datetime.now().weekday()]

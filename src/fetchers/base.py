"""新闻抓取基类和数据模型。"""
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional
import logging

import requests
import feedparser

from config import REQUEST_CONFIG

logger = logging.getLogger(__name__)


@dataclass
class NewsItem:
    """新闻条目数据模型。"""

    title: str
    url: str
    source: str
    category: str
    summary: str = ""
    publish_time: str = ""
    content: str = ""  # 原始内容，用于生成摘要

    def to_dict(self) -> dict:
        """转换为字典。"""
        return {
            "title": self.title,
            "url": self.url,
            "source": self.source,
            "category": self.category,
            "summary": self.summary,
            "publish_time": self.publish_time,
        }


class BaseFetcher:
    """新闻抓取基类。"""

    def __init__(self, category: str, source_name: str):
        """初始化抓取器。

        Args:
            category: 新闻类别。
            source_name: 新闻源名称。
        """
        self.category = category
        self.source_name = source_name
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": REQUEST_CONFIG["user_agent"],
        })

    def fetch(self, limit: int = 10) -> List[NewsItem]:
        """获取新闻列表。

        Args:
            limit: 最大获取数量。

        Returns:
            新闻列表。
        """
        raise NotImplementedError

    def fetch_rss(self, url: str, limit: int = 10) -> List[NewsItem]:
        """从 RSS 源获取新闻。

        Args:
            url: RSS 地址。
            limit: 最大获取数量。

        Returns:
            新闻列表。
        """
        try:
            response = self.session.get(
                url,
                timeout=REQUEST_CONFIG["timeout"],
            )
            response.raise_for_status()

            feed = feedparser.parse(response.content)
            items = []

            for entry in feed.entries[:limit]:
                # 获取发布时间
                publish_time = ""
                if hasattr(entry, "published"):
                    publish_time = entry.published
                elif hasattr(entry, "pubDate"):
                    publish_time = entry.pubDate

                # 获取内容
                content = ""
                if hasattr(entry, "summary"):
                    content = entry.summary
                elif hasattr(entry, "description"):
                    content = entry.description

                item = NewsItem(
                    title=entry.get("title", ""),
                    url=entry.get("link", ""),
                    source=self.source_name,
                    category=self.category,
                    publish_time=publish_time,
                    content=self._clean_html(content),
                )
                items.append(item)

            logger.info(f"从 {self.source_name} 获取到 {len(items)} 条新闻")
            return items

        except Exception as e:
            logger.error(f"从 {self.source_name} 获取 RSS 失败: {e}")
            return []

    def fetch_json(self, url: str, limit: int = 10) -> List[NewsItem]:
        """从 JSON API 获取新闻。

        Args:
            url: API 地址。
            limit: 最大获取数量。

        Returns:
            新闻列表。
        """
        raise NotImplementedError

    def _clean_html(self, text: str) -> str:
        """清理 HTML 标签。

        Args:
            text: 原始文本。

        Returns:
            清理后的文本。
        """
        import re
        # 移除 HTML 标签
        text = re.sub(r"<[^>]+>", "", text)
        # 移除多余空白
        text = re.sub(r"\s+", " ", text)
        return text.strip()

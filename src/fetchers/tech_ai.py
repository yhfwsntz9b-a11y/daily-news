"""科技/AI 新闻抓取器。"""
import logging
from typing import List

from .base import BaseFetcher, NewsItem

logger = logging.getLogger(__name__)


class TechAIFetcher(BaseFetcher):
    """科技/AI 新闻抓取器。"""

    def __init__(self):
        """初始化科技/AI 新闻抓取器。"""
        super().__init__(category="科技/AI", source_name="科技媒体")

    def fetch(self, limit: int = 10) -> List[NewsItem]:
        """获取科技/AI 新闻。

        Args:
            limit: 最大获取数量。

        Returns:
            新闻列表。
        """
        items = []

        # 尝试从多个源获取
        sources = [
            ("https://36kr.com/feed", "36氪"),
            ("https://www.huxiu.com/rss/0.xml", "虎嗅"),
        ]

        for url, source in sources:
            try:
                self.source_name = source
                rss_items = self.fetch_rss(url, limit=limit)
                items.extend(rss_items)
                if len(items) >= limit:
                    break
            except Exception as e:
                logger.warning(f"从 {source} 获取新闻失败: {e}")
                continue

        # 去重并限制数量
        seen = set()
        unique_items = []
        for item in items:
            if item.title not in seen:
                seen.add(item.title)
                unique_items.append(item)
                if len(unique_items) >= limit:
                    break

        logger.info(f"科技/AI 新闻获取完成，共 {len(unique_items)} 条")
        return unique_items

"""财经/金融新闻抓取器。"""
import logging
from typing import List

from .base import BaseFetcher, NewsItem

logger = logging.getLogger(__name__)


class FinanceFetcher(BaseFetcher):
    """财经/金融新闻抓取器。"""

    def __init__(self):
        """初始化财经新闻抓取器。"""
        super().__init__(category="财经/金融", source_name="财经媒体")

    def fetch(self, limit: int = 10) -> List[NewsItem]:
        """获取财经新闻。

        Args:
            limit: 最大获取数量。

        Returns:
            新闻列表。
        """
        items = []

        # 尝试从多个源获取
        sources = [
            ("https://www.jwview.com/rss/jinghua.xml", "经济观察报"),
            ("https://www.yicai.com/rss/", "第一财经"),
            ("https://www.caixin.com/rss/", "财新网"),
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

        logger.info(f"财经新闻获取完成，共 {len(unique_items)} 条")
        return unique_items

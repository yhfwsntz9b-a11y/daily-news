"""社会/热点新闻抓取器。"""
import json
import logging
import re
from typing import List

from .base import BaseFetcher, NewsItem

logger = logging.getLogger(__name__)


class SocietyFetcher(BaseFetcher):
    """社会/热点新闻抓取器。"""

    def __init__(self):
        """初始化社会热点抓取器。"""
        super().__init__(category="社会/热点", source_name="热搜榜")

    def fetch(self, limit: int = 10) -> List[NewsItem]:
        """获取社会热点新闻。

        Args:
            limit: 最大获取数量。

        Returns:
            新闻列表。
        """
        items = []

        # 尝试从微博热搜获取
        try:
            weibo_items = self._fetch_weibo_hot(limit=limit)
            items.extend(weibo_items)
        except Exception as e:
            logger.warning(f"从微博热搜获取失败: {e}")

        # 尝试从百度热搜获取
        if len(items) < limit:
            try:
                baidu_items = self._fetch_baidu_hot(limit=limit - len(items))
                items.extend(baidu_items)
            except Exception as e:
                logger.warning(f"从百度热搜获取失败: {e}")

        # 尝试从知乎热榜获取
        if len(items) < limit:
            try:
                zhihu_items = self._fetch_zhihu_hot(limit=limit - len(items))
                items.extend(zhihu_items)
            except Exception as e:
                logger.warning(f"从知乎热榜获取失败: {e}")

        # 去重并限制数量
        seen = set()
        unique_items = []
        for item in items:
            if item.title not in seen:
                seen.add(item.title)
                unique_items.append(item)
                if len(unique_items) >= limit:
                    break

        logger.info(f"社会热点获取完成，共 {len(unique_items)} 条")
        return unique_items

    def _fetch_weibo_hot(self, limit: int = 10) -> List[NewsItem]:
        """从微博热搜获取热点。

        Args:
            limit: 最大获取数量。

        Returns:
            新闻列表。
        """
        import time

        url = "https://weibo.com/ajax/side/hotSearch"
        items = []

        try:
            response = self.session.get(url, timeout=10)
            data = response.json()

            if data.get("ok") == 1:
                hot_list = data.get("data", {}).get("realtime", [])

                for item in hot_list[:limit]:
                    # 跳过广告
                    if item.get("is_ad", 0) == 1:
                        continue

                    title = item.get("note", "")
                    word = item.get("word", "")

                    news_item = NewsItem(
                        title=title or word,
                        url=f"https://s.weibo.com/weibo?q=%23{word}%23",
                        source="微博热搜",
                        category=self.category,
                        publish_time="",
                        content=item.get("desc", ""),
                    )
                    items.append(news_item)

            logger.info(f"从微博热搜获取到 {len(items)} 条")

        except Exception as e:
            logger.error(f"微博热搜获取失败: {e}")

        return items

    def _fetch_baidu_hot(self, limit: int = 10) -> List[NewsItem]:
        """从百度热搜获取热点。

        Args:
            limit: 最大获取数量。

        Returns:
            新闻列表。
        """
        url = "https://top.baidu.com/board?tab=realtime&api=1"
        items = []

        try:
            response = self.session.get(url, timeout=10)
            data = response.json()

            hot_list = data.get("data", {}).get("cards", [])
            if hot_list:
                content_list = hot_list[0].get("content", [])

                for item in content_list[:limit]:
                    news_item = NewsItem(
                        title=item.get("word", ""),
                        url=item.get("url", ""),
                        source="百度热搜",
                        category=self.category,
                        publish_time="",
                        content=item.get("desc", ""),
                    )
                    items.append(news_item)

            logger.info(f"从百度热搜获取到 {len(items)} 条")

        except Exception as e:
            logger.error(f"百度热搜获取失败: {e}")

        return items

    def _fetch_zhihu_hot(self, limit: int = 10) -> List[NewsItem]:
        """从知乎热榜获取热点。

        Args:
            limit: 最大获取数量。

        Returns:
            新闻列表。
        """
        url = "https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total"
        items = []

        try:
            response = self.session.get(url, timeout=10)
            data = response.json()

            hot_list = data.get("data", [])

            for item in hot_list[:limit]:
                target = item.get("target", {})
                title = target.get("title", "")
                url_path = target.get("url", "")

                news_item = NewsItem(
                    title=title,
                    url=url_path if url_path.startswith("http") else f"https://www.zhihu.com{url_path}",
                    source="知乎热榜",
                    category=self.category,
                    publish_time="",
                    content=target.get("excerpt", ""),
                )
                items.append(news_item)

            logger.info(f"从知乎热榜获取到 {len(items)} 条")

        except Exception as e:
            logger.error(f"知乎热榜获取失败: {e}")

        return items

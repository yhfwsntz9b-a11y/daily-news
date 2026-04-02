"""成都本地新闻抓取器。"""
import logging
from typing import List

from .base import BaseFetcher, NewsItem

logger = logging.getLogger(__name__)


class ChengduFetcher(BaseFetcher):
    """成都本地新闻抓取器。"""

    def __init__(self):
        """初始化成都本地新闻抓取器。"""
        super().__init__(category="成都本地", source_name="成都媒体")

    def fetch(self, limit: int = 10) -> List[NewsItem]:
        """获取成都本地新闻。

        Args:
            limit: 最大获取数量。

        Returns:
            新闻列表。
        """
        items = []

        # 尝试从多个源获取
        sources = [
            ("https://www.chengdu.cn/rss/chengdu.xml", "成都全搜索"),
            ("https://sichuan.scol.com.cn/rss/0001.xml", "四川在线"),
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

        # 如果 RSS 获取不足，尝试 API
        if len(items) < limit:
            try:
                api_items = self._fetch_from_api(limit - len(items))
                items.extend(api_items)
            except Exception as e:
                logger.warning(f"从 API 获取成都新闻失败: {e}")

        # 去重并限制数量
        seen = set()
        unique_items = []
        for item in items:
            if item.title not in seen:
                seen.add(item.title)
                unique_items.append(item)
                if len(unique_items) >= limit:
                    break

        logger.info(f"成都本地新闻获取完成，共 {len(unique_items)} 条")
        return unique_items

    def _fetch_from_api(self, limit: int = 10) -> List[NewsItem]:
        """从 API 获取成都新闻。

        Args:
            limit: 最大获取数量。

        Returns:
            新闻列表。
        """
        # 使用公开的新闻 API 或搜索接口
        items = []

        try:
            # 尝试从天眼查或其他公开接口获取
            # 这里使用简化的实现
            url = "https://www.chengdu.gov.cn/zwgk/zwdt/list.html"
            response = self.session.get(url, timeout=10)

            if response.status_code == 200:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(response.text, "lxml")

                # 解析新闻列表
                news_list = soup.select(".news-list li") or soup.select(".list li")

                for news in news_list[:limit]:
                    try:
                        link = news.find("a")
                        if link:
                            title = link.get_text(strip=True)
                            href = link.get("href", "")

                            if not href.startswith("http"):
                                href = "https://www.chengdu.gov.cn" + href

                            news_item = NewsItem(
                                title=title,
                                url=href,
                                source="成都市政府",
                                category=self.category,
                                publish_time="",
                            )
                            items.append(news_item)
                    except Exception:
                        continue

                logger.info(f"从成都市政府网站获取到 {len(items)} 条")

        except Exception as e:
            logger.error(f"从 API 获取成都新闻失败: {e}")

        return items

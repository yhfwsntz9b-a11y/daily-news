"""新闻抓取模块。"""
from .base import BaseFetcher, NewsItem
from .tech_ai import TechAIFetcher
from .finance import FinanceFetcher
from .society import SocietyFetcher
from .chengdu import ChengduFetcher

__all__ = [
    "BaseFetcher",
    "NewsItem",
    "TechAIFetcher",
    "FinanceFetcher",
    "SocietyFetcher",
    "ChengduFetcher",
]

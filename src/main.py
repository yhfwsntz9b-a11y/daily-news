"""每日热点新闻主程序。"""
import logging
import os
from datetime import datetime
from typing import Dict, List

from config import NEWS_CATEGORIES, EMAIL_CONFIG
from src.fetchers import TechAIFetcher, FinanceFetcher, SocietyFetcher, ChengduFetcher
from src.ai import Summarizer
from src.generator import HTMLBuilder
from src.email import EmailSender

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def fetch_all_news() -> Dict[str, List]:
    """获取所有类别的新闻。

    Returns:
        按类别分组的新闻数据。
    """
    news_data = {}

    fetchers = {
        "tech_ai": TechAIFetcher(),
        "finance": FinanceFetcher(),
        "society": SocietyFetcher(),
        "chengdu": ChengduFetcher(),
    }

    for category in NEWS_CATEGORIES:
        key = category["key"]
        limit = category["limit"]

        logger.info(f"正在获取 {category['name']} 新闻...")
        fetcher = fetchers.get(key)

        if fetcher:
            items = fetcher.fetch(limit=limit)
            news_data[key] = items
            logger.info(f"{category['name']} 获取完成: {len(items)} 条")
        else:
            logger.warning(f"未找到 {key} 的抓取器")
            news_data[key] = []

    return news_data


def generate_summaries(news_data: Dict[str, List]) -> Dict[str, List]:
    """为新闻生成 AI 摘要。

    Args:
        news_data: 原始新闻数据。

    Returns:
        添加摘要后的新闻数据。
    """
    logger.info("开始生成 AI 摘要...")

    try:
        summarizer = Summarizer()
    except ValueError as e:
        logger.error(f"初始化摘要生成器失败: {e}")
        return news_data

    for key, items in news_data.items():
        logger.info(f"为 {key} 生成摘要...")
        for item in items:
            if not item.summary:
                try:
                    item.summary = summarizer.summarize(item.title, item.content)
                except Exception as e:
                    logger.warning(f"生成摘要失败: {e}")
                    item.summary = ""

    logger.info("AI 摘要生成完成")
    return news_data


def generate_html(news_data: Dict[str, List]) -> str:
    """生成 HTML 页面。

    Args:
        news_data: 新闻数据。

    Returns:
        HTML 字符串。
    """
    logger.info("生成 HTML 页面...")
    builder = HTMLBuilder()
    html = builder.build(news_data)
    return html


def send_email(html_content: str, to_addr: str = None) -> bool:
    """发送邮件。

    Args:
        html_content: HTML 内容。
        to_addr: 收件人地址，默认从环境变量获取。

    Returns:
        是否发送成功。
    """
    to_addr = to_addr or os.getenv("EMAIL_TO")
    if not to_addr:
        logger.error("未配置收件人地址")
        return False

    try:
        sender = EmailSender()
        subject = EMAIL_CONFIG["subject"]

        success = sender.send(
            to_addr=to_addr,
            subject=subject,
            html_content=html_content,
        )

        return success

    except Exception as e:
        logger.error(f"发送邮件失败: {e}")
        return False


def save_html(html_content: str, output_path: str = None) -> None:
    """保存 HTML 到文件（用于调试）。

    Args:
        html_content: HTML 内容。
        output_path: 输出路径。
    """
    output_path = output_path or "output/news.html"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    logger.info(f"HTML 已保存到: {output_path}")


def main():
    """主函数。"""
    logger.info("=" * 50)
    logger.info(f"每日热点新闻 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 50)

    # 1. 获取新闻
    news_data = fetch_all_news()

    # 2. 生成摘要
    news_data = generate_summaries(news_data)

    # 3. 生成 HTML
    html_content = generate_html(news_data)

    # 4. 保存 HTML（可选，用于调试）
    save_html(html_content)

    # 5. 发送邮件
    success = send_email(html_content)

    if success:
        logger.info("✅ 每日新闻推送完成！")
    else:
        logger.warning("⚠️ 邮件发送失败，请检查配置")

    return success


if __name__ == "__main__":
    main()

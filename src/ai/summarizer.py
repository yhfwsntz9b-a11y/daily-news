"""使用通义千问生成新闻摘要。"""
import logging
import os
from typing import Optional

import dashscope
from dashscope import Generation

from config import AI_CONFIG

logger = logging.getLogger(__name__)


class Summarizer:
    """新闻摘要生成器。"""

    def __init__(self, api_key: Optional[str] = None):
        """初始化摘要生成器。

        Args:
            api_key: 通义千问 API Key，如未提供则从环境变量获取。
        """
        self.api_key = api_key or os.getenv("QWEN_API_KEY")
        if not self.api_key:
            raise ValueError("请设置 QWEN_API_KEY 环境变量或传入 api_key 参数")

        dashscope.api_key = self.api_key
        self.model = AI_CONFIG["model"]
        self.max_tokens = AI_CONFIG["max_tokens"]
        self.temperature = AI_CONFIG["temperature"]

    def summarize(self, title: str, content: Optional[str] = None) -> str:
        """生成新闻摘要。

        Args:
            title: 新闻标题。
            content: 新闻内容（可选）。

        Returns:
            新闻摘要（50-100字）。
        """
        # 构建 prompt
        prompt = self._build_prompt(title, content)

        try:
            response = Generation.call(
                model=self.model,
                prompt=prompt,
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                result_format="text",
            )

            if response.status_code == 200:
                summary = response.output.text.strip()
                # 清理可能的前缀
                summary = summary.replace("摘要：", "").replace("摘要:", "").strip()
                logger.debug(f"生成摘要: {title[:20]}... -> {summary[:30]}...")
                return summary
            else:
                logger.error(f"API 调用失败: {response.code} - {response.message}")
                return self._fallback_summary(title, content)

        except Exception as e:
            logger.error(f"生成摘要失败: {e}")
            return self._fallback_summary(title, content)

    def summarize_batch(self, items: list) -> list:
        """批量生成新闻摘要。

        Args:
            items: 新闻列表，每个元素为 NewsItem 或字典。

        Returns:
            添加摘要后的新闻列表。
        """
        for item in items:
            # 获取标题和内容
            if hasattr(item, "title"):
                title = item.title
                content = item.content
            else:
                title = item.get("title", "")
                content = item.get("content", "")

            # 生成摘要
            if title:
                summary = self.summarize(title, content)
                if hasattr(item, "summary"):
                    item.summary = summary
                else:
                    item["summary"] = summary

        return items

    def _build_prompt(self, title: str, content: Optional[str] = None) -> str:
        """构建摘要生成的 prompt。

        Args:
            title: 新闻标题。
            content: 新闻内容。

        Returns:
            完整 prompt。
        """
        prompt = f"""请用50-100字概括以下新闻要点，要求简洁清晰，突出关键信息：
标题：{title}"""

        if content and len(content) > 10:
            # 限制内容长度，避免过长
            content_preview = content[:500] if len(content) > 500 else content
            prompt += f"\n内容：{content_preview}"

        prompt += "\n\n摘要："
        return prompt

    def _fallback_summary(self, title: str, content: Optional[str] = None) -> str:
        """生成降级摘要（当 API 失败时）。

        Args:
            title: 新闻标题。
            content: 新闻内容。

        Returns:
            降级摘要。
        """
        if content and len(content) > 50:
            # 截取内容前 100 字作为摘要
            return content[:100] + "..."
        else:
            # 使用标题作为摘要
            return title

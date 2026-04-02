"""邮件发送功能。"""
import logging
import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.utils import formatdate
from typing import Optional

from config import EMAIL_CONFIG

logger = logging.getLogger(__name__)


class EmailSender:
    """邮件发送器。"""

    def __init__(
        self,
        smtp_server: Optional[str] = None,
        smtp_port: int = 465,
        smtp_user: Optional[str] = None,
        smtp_pass: Optional[str] = None,
    ):
        """初始化邮件发送器。

        Args:
            smtp_server: SMTP 服务器地址。
            smtp_port: SMTP 端口，默认 465（SSL）。
            smtp_user: SMTP 用户名。
            smtp_pass: SMTP 密码/授权码。
        """
        self.smtp_server = smtp_server or os.getenv("SMTP_SERVER")
        self.smtp_port = int(os.getenv("SMTP_PORT", smtp_port))
        self.smtp_user = smtp_user or os.getenv("SMTP_USER")
        self.smtp_pass = smtp_pass or os.getenv("SMTP_PASS")

        if not all([self.smtp_server, self.smtp_user, self.smtp_pass]):
            raise ValueError("请配置 SMTP 相关环境变量")

    def send(
        self,
        to_addr: str,
        subject: str,
        html_content: str,
        from_name: Optional[str] = None,
    ) -> bool:
        """发送邮件。

        Args:
            to_addr: 收件人地址。
            subject: 邮件主题。
            html_content: HTML 内容。
            from_name: 发件人名称。

        Returns:
            是否发送成功。
        """
        try:
            # 构建邮件
            msg = MIMEMultipart("alternative")
            msg["From"] = f"{from_name or EMAIL_CONFIG['from_name']} <{self.smtp_user}>"
            msg["To"] = to_addr
            msg["Subject"] = subject
            msg["Date"] = formatdate(localtime=True)

            # 添加 HTML 内容
            html_part = MIMEText(html_content, "html", "utf-8")
            msg.attach(html_part)

            # 发送邮件
            with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port) as server:
                server.login(self.smtp_user, self.smtp_pass)
                server.sendmail(self.smtp_user, [to_addr], msg.as_string())

            logger.info(f"邮件发送成功: {to_addr}")
            return True

        except Exception as e:
            logger.error(f"邮件发送失败: {e}")
            return False

    def send_with_text(
        self,
        to_addr: str,
        subject: str,
        html_content: str,
        text_content: str,
        from_name: Optional[str] = None,
    ) -> bool:
        """发送带纯文本备选的邮件。

        Args:
            to_addr: 收件人地址。
            subject: 邮件主题。
            html_content: HTML 内容。
            text_content: 纯文本内容。
            from_name: 发件人名称。

        Returns:
            是否发送成功。
        """
        try:
            # 构建邮件
            msg = MIMEMultipart("alternative")
            msg["From"] = f"{from_name or EMAIL_CONFIG['from_name']} <{self.smtp_user}>"
            msg["To"] = to_addr
            msg["Subject"] = subject
            msg["Date"] = formatdate(localtime=True)

            # 添加纯文本内容
            text_part = MIMEText(text_content, "plain", "utf-8")
            msg.attach(text_part)

            # 添加 HTML 内容
            html_part = MIMEText(html_content, "html", "utf-8")
            msg.attach(html_part)

            # 发送邮件
            with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port) as server:
                server.login(self.smtp_user, self.smtp_pass)
                server.sendmail(self.smtp_user, [to_addr], msg.as_string())

            logger.info(f"邮件发送成功: {to_addr}")
            return True

        except Exception as e:
            logger.error(f"邮件发送失败: {e}")
            return False

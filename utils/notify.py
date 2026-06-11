# -*- coding: utf-8 -*-
"""
通知工具。支持钉钉机器人、邮件等告警通知。
"""
import json
import requests


class DingTalkNotifier:
    """钉钉机器人通知"""

    def __init__(self, webhook_url):
        self.webhook_url = webhook_url

    def send_markdown(self, title, text):
        """发送 Markdown 消息"""
        payload = {
            "msgtype": "markdown",
            "markdown": {
                "title": title,
                "text": text
            }
        }
        return self._send(payload)

    def send_text(self, content):
        """发送文本消息"""
        payload = {
            "msgtype": "text",
            "text": {"content": content}
        }
        return self._send(payload)

    def _send(self, payload):
        try:
            resp = requests.post(self.webhook_url, json=payload, timeout=10)
            return resp.json()
        except Exception as e:
            print(f"DingTalk notification failed: {e}")
            return None


def build_quality_alert_message(report):
    """根据报告生成告警消息"""
    total = report.get("total", 0)
    passed = report.get("passed", 0)
    failed = report.get("failed", 0)
    pass_rate = f"{passed/total:.1%}" if total else "N/A"

    lines = [
        f"## 数据质量巡检报告",
        f"- 检查时间: {report.get(report_time, N/A)}",
        f"- 总数: {total}",
        f"- 通过: {passed}",
        f"- 失败: {failed}",
        f"- 通过率: {pass_rate}",
    ]

    if failed:
        lines.append("\n### 失败详情")
        for r in report.get("results", []):
            if r.get("outcome") == "failed":
                lines.append(f"- {r.get(test_id, N/A)}")

    return "\n".join(lines)

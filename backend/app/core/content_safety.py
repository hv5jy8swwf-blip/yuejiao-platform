import re
from typing import Optional

BLOCKED_KEYWORDS = [
    "银行卡号", "信用卡", "密码", "验证码", "转账", "汇款",
    "裸聊", "色情", "赌博", "毒品", "枪支", "弹药",
    "政治敏感", "领导人", "反革命",
    "代写论文", "代考", "舞弊",
]

SENSITIVE_PATTERNS = [
    r"\b\d{16,19}\b",     # credit card number
    r"\b1[3-9]\d{9}\b",   # phone number (mass leakage)
]

ViolationLevel = Optional[str]  # None = safe, "block" / "flag"


def check_content(text: str) -> tuple[bool, str]:
    """Returns (is_safe, reason). If not safe, the content should be blocked."""
    for kw in BLOCKED_KEYWORDS:
        if kw in text:
            return False, f"包含违规内容：{kw}"
    for pattern in SENSITIVE_PATTERNS:
        if re.search(pattern, text):
            return False, "包含敏感信息泄露风险"
    return True, ""


def filter_response(content: str) -> str:
    """Post-process LLM output to remove sensitive content."""
    for kw in BLOCKED_KEYWORDS:
        if kw in content:
            content = content.replace(kw, "***")
    for pattern in SENSITIVE_PATTERNS:
        content = re.sub(pattern, "****", content)
    return content

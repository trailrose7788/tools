import json
import re
from urllib.request import Request, urlopen

from app.config import Settings


class LocalDevelopmentTranslator:
    _TERM_TRANSLATIONS = {
        "computer network": "计算机网络",
        "neural network": "神经网络",
        "machine learning": "机器学习",
        "deep learning": "深度学习",
        "packet routing": "数据包路由",
        "routing": "路由",
        "next hop": "下一跳",
        "packet": "数据包",
        "network": "网络",
        "algorithm": "算法",
        "data structure": "数据结构",
        "database": "数据库",
        "operating system": "操作系统",
        "process": "进程",
        "memory": "内存",
        "cache": "缓存",
        "server": "服务器",
        "client": "客户端",
        "request": "请求",
        "response": "响应",
        "function": "函数",
        "variable": "变量",
        "class": "类",
        "component": "组件",
        "system": "系统",
        "method": "方法",
        "model": "模型",
        "training": "训练",
        "inference": "推理",
        "embedding": "向量表示",
        "vector": "向量",
        "document": "文档",
        "course": "课程",
    }

    def translate(self, text: str, source_language: str, target_language: str) -> str:
        if target_language.lower() not in {"zh", "zh-cn"}:
            return text
        translated = text.strip()
        for source, target in sorted(self._TERM_TRANSLATIONS.items(), key=lambda item: -len(item[0])):
            translated = re.sub(rf"\b{re.escape(source)}\b", target, translated, flags=re.IGNORECASE)
        translated = re.sub(r"\bthe\b", "该", translated, flags=re.IGNORECASE)
        translated = re.sub(r"\buses\b", "使用", translated, flags=re.IGNORECASE)
        translated = re.sub(r"\bto choose\b", "来选择", translated, flags=re.IGNORECASE)
        translated = re.sub(r"\bchooses\b", "选择", translated, flags=re.IGNORECASE)
        translated = re.sub(r"\bmove\b", "移动", translated, flags=re.IGNORECASE)
        translated = re.sub(r"\bis\b", "是", translated, flags=re.IGNORECASE)
        translated = re.sub(r"\bare\b", "是", translated, flags=re.IGNORECASE)
        translated = re.sub(r"\band\b", "和", translated, flags=re.IGNORECASE)
        translated = re.sub(r"\bthe next hop\b", "下一跳", translated, flags=re.IGNORECASE)
        return translated


class OpenAICompatibleTranslator:
    def __init__(self, settings: Settings):
        if not settings.openai_api_key:
            raise ValueError("OpenAI API key is not configured")
        self._settings = settings

    def translate(self, text: str, source_language: str, target_language: str) -> str:
        body = json.dumps(
            {
                "model": self._settings.openai_model,
                "messages": [
                    {
                        "role": "system",
                        "content": ("Translate the user's classroom sentence into Simplified Chinese. Return only the translation."),
                    },
                    {"role": "user", "content": text},
                ],
                "temperature": 0,
            }
        ).encode()
        request = Request(
            f"{self._settings.openai_base_url.rstrip('/')}/chat/completions",
            data=body,
            headers={
                "Authorization": f"Bearer {self._settings.openai_api_key}",
                "Content-Type": "application/json",
            },
            method="POST",
        )
        with urlopen(request, timeout=self._settings.translation_timeout_seconds) as response:
            payload = json.load(response)
        return payload["choices"][0]["message"]["content"].strip()

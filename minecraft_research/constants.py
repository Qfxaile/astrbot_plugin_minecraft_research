"""外部来源与请求限制常量。"""

from typing import Final

WIKI_ENDPOINTS: Final[dict[str, dict[str, str]]] = {
    "zh": {
        "api": "https://zh.minecraft.wiki/api.php",
        "base": "https://zh.minecraft.wiki/w/",
        "name": "中文 Minecraft Wiki",
    },
    "en": {
        "api": "https://minecraft.wiki/api.php",
        "base": "https://minecraft.wiki/w/",
        "name": "Minecraft Wiki",
    },
}
USER_AGENT: Final = "AstrBot-Minecraft-Research/0.1"
REQUEST_TIMEOUT_SECONDS: Final = 20
MAX_CONTENT_CHARS: Final = 30000
MAX_DOWNLOAD_BYTES: Final = 2 * 1024 * 1024

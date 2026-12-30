#!/usr/bin/env python3
"""
扫描 audio/ 目录下的音频和视频文件，自动生成 playlist.json。

推荐目录结构：
  audio/
    京剧/
      01-空城计 - 马连良.mp3
      02-贵妃醉酒 - 梅兰芳.mp3
    黄梅戏/
      女驸马 - 严凤英.mp3

用法：
  python3 scripts/generate_playlist.py
"""

import json
import re
from pathlib import Path
from urllib.parse import quote

AUDIO_EXTS = {".mp3", ".m4a", ".aac", ".ogg", ".wav", ".flac", ".opus"}
VIDEO_EXTS = {".mp4", ".webm", ".mkv", ".mov"}

ROOT = Path(__file__).resolve().parent.parent
AUDIO_DIR = ROOT / "audio"
OUTPUT_FILE = ROOT / "playlist.json"


def parse_filename(stem: str):
    # 去掉开头的序号前缀，如 "01-" 或 "01." 或 "01 "
    cleaned = re.sub(r"^\d+[\s._-]+", "", stem).strip()
    if " - " in cleaned:
        title, artist = cleaned.split(" - ", 1)
        return title.strip(), artist.strip()
    return cleaned or stem, ""


def main():
    if not AUDIO_DIR.exists():
        print(f"未找到目录: {AUDIO_DIR}")
        return

    items = []
    files = sorted(
        p for p in AUDIO_DIR.rglob("*")
        if p.is_file() and p.suffix.lower() in (AUDIO_EXTS | VIDEO_EXTS)
    )

    for idx, path in enumerate(files, start=1):
        rel = path.relative_to(ROOT)
        parts = path.relative_to(AUDIO_DIR).parts
        genre = parts[0] if len(parts) > 1 else "京剧"
        title, artist = parse_filename(path.stem)
        ext = path.suffix.lower()
        media_type = "audio" if ext in AUDIO_EXTS else "video"
        # 对路径做 URL 编码，确保中文文件名在浏览器中正常加载
        encoded_url = "./" + "/".join(quote(part) for part in rel.parts)

        items.append({
            "id": f"item_{idx:04d}",
            "genre": genre,
            "title": title,
            "artist": artist,
            "url": encoded_url,
            "mediaType": media_type,
        })

    OUTPUT_FILE.write_text(
        json.dumps(items, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"已生成 {OUTPUT_FILE}，共收录 {len(items)} 段戏曲。")


if __name__ == "__main__":
    main()

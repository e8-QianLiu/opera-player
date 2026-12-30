#!/usr/bin/env python3
"""
扫描 audio/ 目录下的音频和视频文件，自动生成 playlist.json。

推荐目录结构（视频与音频直接放在同一剧种目录下，无需单独建视频文件夹）：
  audio/
    京剧/
      01-空城计 - 马连良.mp3
      02-贵妃醉酒 - 梅兰芳.mp3
      03-盗御马 - 侯喜瑞.mp4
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
EXTERNAL_LINKS_FILE = ROOT / "external_links.json"
OUTPUT_FILE = ROOT / "playlist.json"


def normalize_genre(raw_genre: str) -> str:
    # 去除括号备注及末尾“视频/音频/影像/录像/mp4/mp3”等媒体后缀，保证剧种分类干净
    cleaned = re.sub(r"[（(][^）)]*[）)]", "", raw_genre or "")
    cleaned = re.sub(r"(?:视频|音频|影像|录像|mp4|mp3)+$", "", cleaned, flags=re.IGNORECASE).strip()
    return cleaned or "其他戏曲"


def normalize_artist(raw_artist: str) -> str:
    # 去除括号备注及末尾媒体后缀，让同一名家的音频和视频合并到同一词条下
    cleaned = re.sub(r"[（(][^）)]*[）)]", "", raw_artist or "").strip()
    if not cleaned:
        return ""
    parts = re.split(r"([/、,&，])", cleaned)
    result = []
    for i, part in enumerate(parts):
        if i % 2 == 1:
            result.append("、" if part in (",", "，", "、") else part)
        else:
            item = re.sub(r"(?:\s*[-_·]?\s*(?:视频|音频|影像|录像))+$", "", part, flags=re.IGNORECASE).strip()
            result.append(item)
    return "".join(result).strip(" /、,&，")


def parse_filename(stem: str):
    # 去掉开头的序号前缀，如 "01-" 或 "01." 或 "01 "
    cleaned = re.sub(r"^\d+[\s._-]+", "", stem).strip()
    if " - " in cleaned:
        title, artist = cleaned.split(" - ", 1)
        return title.strip(), normalize_artist(artist)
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
        genre = "京剧" if len(parts) == 1 else normalize_genre(parts[0])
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

    if EXTERNAL_LINKS_FILE.exists():
        ext_items = json.loads(EXTERNAL_LINKS_FILE.read_text(encoding="utf-8"))
        if isinstance(ext_items, list):
            for ext in ext_items:
                if isinstance(ext, dict) and ext.get("url"):
                    items.append({
                        **ext,
                        "genre": normalize_genre(ext.get("genre", "京剧")),
                        "artist": normalize_artist(ext.get("artist", "")),
                        "mediaType": ext.get("mediaType") or "external",
                    })

    OUTPUT_FILE.write_text(
        json.dumps(items, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"已生成 {OUTPUT_FILE}，共收录 {len(items)} 段戏曲。")


if __name__ == "__main__":
    main()

# 戏曲大字版（老年人极简看戏/听戏网页）

专为家里老人设计的极简大字版戏曲播放器：
- 大字、高对比度、大按钮防误触
- 支持按剧种分类、播完自动下一段、记住上次看到哪
- 纯音频（`.mp3` / `.m4a`）支持**手机息屏继续听**与锁屏控制
- 支持**定时关闭**（30/60 分钟）与**屏幕常亮**开关
- 启动时自动拉取同目录下的 `playlist.json`，支持**远程无感更新片单**

---

## 快速使用步骤（免费方案：GitHub + Cloudflare Pages）

### 1. 批量放入戏曲音频
把下载好的 `.mp3` / `.m4a` 文件按剧种放进 `audio/` 目录（单个文件请控制在 **25 MB** 以内，刚好适合 10～20 分钟一段的戏曲唱段）：

```text
audio/
├── 京剧/
│   ├── 01-空城计 - 马连良.mp3
│   └── 02-贵妃醉酒 - 梅兰芳.mp3
└── 黄梅戏/
    └── 女驸马 - 严凤英.mp3
```

### 2. 一键生成片单 `playlist.json`
在仓库根目录运行：

```bash
python3 scripts/generate_playlist.py
```

脚本会自动扫描 `audio/` 下的文件，按子文件夹名称归类剧种，并生成 `playlist.json`。然后推送到 GitHub：

```bash
git add .
git commit -m "添加戏曲音频"
git push
```

### 3. 免费部署到 Cloudflare Pages
1. 登录 [Cloudflare Dashboard](https://dash.cloudflare.com/) → **Workers & Pages** → **Create** → **Pages** → **Connect to Git**。
2. 选择本仓库 `opera-player`。
3. 构建设置保持默认（Build command 留空，Build output directory 填 `/`），点击部署。
4. 部署完成后会得到一个固定的 `https://xxx.pages.dev` 网址。

### 4. 给老人手机设置一次
用老人手机自带浏览器（Safari / Chrome / 手机浏览器）打开你的 `pages.dev` 网址，点浏览器菜单里的 **「添加到主屏幕」**。以后你只需在电脑上往仓库传新音频并更新 `playlist.json`，老人手机上点开图标就能直接听到新唱段。

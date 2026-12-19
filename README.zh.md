# Text schwärzen Plus

**官方仓库。** 这是 Suilui1 的 Text schwärzen Plus 原始仓库。
最新版本是 [v2.10.105（2026年12月17日）](https://github.com/Suilui1/text-schwaerzen-plus/releases/latest)。
其他副本或分支可能已经过时。

[English](README.md) · [Deutsch](README.de.md) · [Français](README.fr.md) · [Español](README.es.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [日本語](README.ja.md) · 中文

遮蔽图片、PDF 和文本文件中的**文字** — 支持 Windows、Linux、macOS 和 Android。
一切都在本机完成：不联网、不需要账户，不发送任何内容。
名字说明了它的作用：被遮蔽的是图片中的*文字*，而不是图片本身。

![Text schwärzen Plus](notizen/bilder/social-preview-1280x640.png)

## 下载

| 系统 | 文件 |
|---|---|
| Windows | `Text-schwaerzen-Plus-windows-setup.exe`（安装程序：开始菜单、快捷方式、卸载）或不需安装的 `.zip` |
| macOS | `.pkg`（安装 “Text schwärzen Plus.app”）、`.dmg` 或 `-macos-rechner.zip` |
| Linux | `.deb`、`.tar.gz` 或 `-linux-installer.tar.gz`（使用系统的 Python） |
| Android | `.apk` — 不在 Play 商店；设备只询问一次权限 |

**所有版本：** https://github.com/Suilui1/text-schwaerzen-plus/releases/latest — 每个文件都由四个系统共用的一条构建流程生成。

## 它能做什么

- **自动定位：** 地址、电话、IBAN、密钥、标题行、问候语、姓名、代码和客户编号
- **全部：** 每一行识别到的文字
- **选词：** 识别到的词以带复选框的列表显示，勾选的词被遮蔽 — 在图片中的准确位置，在 PDF 中逐页
- **批量：** 一次处理多个文件 — 所有文件使用同一强度，逐文件显示进度
- **检查：** 遮蔽后，“文字真的消失了吗？”报告是否仍有可读文字
- **预览：** 遮蔽前显示规则会命中哪些类型 — 包括电话号码、税号和德国增值税号
- **起始窗口：** 图片、PDF 和文本三张卡片；“最近编辑”直接在程序中打开文件
- **信息：** 两个链接 — GitHub 源码和 julius-k.de
- **手动标记：** 方框、高亮、下划线、删除线、线、箭头、椭圆、文字、印章、模糊 — 可选颜色和粗细，可移动并可拖动把手旋转
- **在 PDF 中搜索：** 在**所有**页面查找词，并遮蔽每一处
- **可搜索的 PDF（可选）：** 添加一层不可见的文字层 — 被遮蔽的 PDF 仍可搜索，而被遮蔽的文字不会回来
- **查看和搜索文本文件：** 独立窗口，标出并统计匹配
- **八种语言**界面（de, en, fr, es, it, pt, ja, zh）
- **保存后：** 结果显示在原文件旁边 — 带 **打开结果** 按钮，并提醒检查结果

## 与其他工具的对比

| 项目 | Text schwärzen Plus | Apple 预览 | Acrobat Pro | 图片编辑器 / 在线工具 |
|---|---|---|---|---|
| 价格与许可 | 免费，MIT | 免费（macOS） | 每月 23.99 欧元 | 大多免费 |
| 自动识别 | OCR 与规则：IBAN、地址、电话、代码 | 无（只能手动） | 按模式搜索并遮蔽 | 无（只能手动） |
| 整份 PDF 与照片 | 可以，附带可勾选的词表 | 只能手动，逐页 | 可以，带 OCR | 无文字识别 |
| 纯文本文件（.txt） | 可以，独立查看器 | 不可以 | 不可以 | 不可以 |
| 安全性（PDF） | 高：页面变成图片，文字无法再复制 | 高，但只有用“涂黑”工具才行 | 高：文字层被移除 | 低：被覆盖的文字常常仍在下面 |
| 平台 | Windows、Linux、macOS、Android | 仅 macOS | Windows、macOS | 取决于工具 |

它做得更好的地方：用 OCR 找出词语，并以带复选框的列表提供，能对一个搜索词在整份 PDF 中遮蔽，还能在四种系统上运行 — 不需要订阅、账户或网络。别人领先的地方：预览和 Acrobat 只删除被遮蔽的段落 — 剩下的文字仍是真正的文字，没有识别错误，可以搜索。这里每一页都会变成图片；按需，程序会根据识别结果添加一层不可见的文字层，因此 PDF 仍可搜索，但这一层可能含有识别错误。没有付费的 Apple 开发者账户时，macOS 首次启动会给出警告。

## 为什么在 PDF 上安全

在文字上画方框看起来不错，但文字仍在下面，可以被选中和复制。本程序把每一页重写为图片，结果默认无法再检索 — 这就是安全的代价，也是有意为之。按需，程序会根据识别结果添加一层不可见的文字层，PDF 仍可搜索，但被遮蔽的文字不会回来。

## 限度（坦率说明）

- 仍需看一眼结果：没有地址或号码的姓名无法可靠识别。
- Android 版本尚未具备桌面版本的全部工具。
- Android 仅支持 64 位设备（arm64）；32 位设备不再受支持。
- macOS 版本未经签名和公证（没有开发者账户）— 首次启动请右键 → 打开。
- 可搜索的 PDF 依赖文字识别；安全的图片 PDF 仍是默认选项。

## 构建与检查

```
pip install pillow pymupdf pytesseract
# 另需 Tesseract 和德语语言文件（deu.traineddata）
```
Windows 和 Linux 版本自带 Tesseract，无需安装。
四个系统共用一条构建流程：`.github/workflows/bauen.yml`。

## 如何检验

每项检查都自报名称，失败就停止 — 没有一项只是打印。
- 电脑（macOS、Windows 10、Ubuntu 26.04）：十二条检查全部通过 — 每个按钮、每个对话框、跨所有页面的 PDF 搜索、带搜索的文本查看、八种语言、100/25/8/7 % 的旋转、配色，各系统结果逐字节、逐像素一致。
- Android：在 Galaxy S10（Android 16）和模拟器上的 14 项设备测试（UIAutomator）— 全部通过。

## 目录结构

| 文件 | 用途 |
|---|---|
| `textschwaerzen/erkennung.py` | 用 Tesseract 逐词识别文字及其位置 |
| `textschwaerzen/regeln.py` | 遮蔽哪些内容（地址、姓名、代码 …） |
| `textschwaerzen/masken.py` | 填充方框 |
| `textschwaerzen/pdf.py` | 将 PDF 页面栅格化并重写 |
| `textschwaerzen/gui.py` | 窗口：选择、词表、框选、进度、文本查看 |
| `textschwaerzen/editor.py` | 标记编辑器：工具、缩放、旋转、搜索 |
| `textschwaerzen/markieren.py` | 标记以及它们如何应用到图片 |
| `textschwaerzen/textdatei.py` | 逐行遮蔽文本文件 |
| `android/` | Android 版本（Kotlin） |
| `.github/workflows/bauen.yml` | 四个系统共用的唯一构建流程 |

## 命令行（用于检查）

```
python -m textschwaerzen --bild 照片.png --modus gezielt
python -m textschwaerzen --pdf 合同.pdf --modus alles
python -m textschwaerzen --text 纪要.txt --modus alles
```

结果显示在原文件旁边，名为 `<name>-bearbeitet.<ext>`（德语界面）或
`<name>-edited.<ext>`（英语界面）。

## 源代码与许可

源代码：https://github.com/Suilui1/text-schwaerzen-plus · 许可：[LICENSE](LICENSE) · 反馈：[issues](https://github.com/Suilui1/text-schwaerzen-plus/issues)

## 通过 Obtainium 安装 Android 版

每次发布都附带 Android 版本的 **APK**。如果不想通过 Google 发布，可以使用
[Obtainium](https://github.com/ImranR98/Obtainium)：一个免费的应用，读取 GitHub 上的
发布，并从那里让应用保持更新。

1. 安装一次 **Obtainium**（从其发布页获取 APK）。
2. 在 Obtainium 中点 **+**，并粘贴这个地址：
   `https://github.com/Suilui1/text-schwaerzen-plus`
3. 点 **添加**，安装它找到的版本 — 完成。

之后 Obtainium 会就每个新版本发出提示，并下载、安装。应用使用固定的密钥签名，因此更新时
无需卸载。

**注意：** 如果设备上仍有一个用不同密钥签名的很旧的测试版，需要**删除一次**。
安装时 Obtainium 会说明这一点。

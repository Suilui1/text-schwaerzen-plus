# Text schwärzen Plus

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
- **查看和搜索文本文件：** 独立窗口，标出并统计匹配
- **八种语言**界面（de, en, fr, es, it, pt, ja, zh）

## 为什么在 PDF 上安全

在文字上画方框看起来不错，但文字仍在下面，可以被选中和复制。本程序把每一页重写为图片，结果无法再检索 — 这就是安全的代价，也是有意为之。

## 限度（坦率说明）

- 仍需看一眼结果：没有地址或号码的姓名无法可靠识别。
- Android 版本尚未具备桌面版本的全部工具。
- Android 仅支持 64 位设备（arm64）；32 位设备不再受支持。
- macOS 版本未经签名和公证（没有开发者账户）— 首次启动请右键 → 打开。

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

## 源代码与许可

源代码：https://github.com/Suilui1/text-schwaerzen-plus · 许可：[LICENSE](LICENSE) · 反馈：[issues](https://github.com/Suilui1/text-schwaerzen-plus/issues)

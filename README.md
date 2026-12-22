# 陈少 · 英语单词朗读 1.0.0

[最新正式版](https://github.com/chenshao1998/english-word-pronouncer/releases/latest) · [下载 1.0.0 完整 ZIP](https://github.com/chenshao1998/english-word-pronouncer/releases/download/v1.0.0/english-word-pronouncer-v1.0.0-macOS.zip) · [校验文件](https://github.com/chenshao1998/english-word-pronouncer/releases/download/v1.0.0/SHA256SUMS.txt) · [版本记录](https://github.com/chenshao1998/english-word-pronouncer/releases)

## 1.0.0 首次正式发布

用本机语音合成美音、英音和慢速拆读，生成带波形和音标的可播放 HTML。本版包含完整技能目录、宿主配置与使用说明。校验文件与 ZIP 分开提供。

**适用环境**　macOS、Python 3、系统 say 与 afconvert，以及英语语音。内嵌播放取决于 AI 工具，不能内嵌时可用浏览器打开生成的 HTML。

## 安装与升级

下载 `english-word-pronouncer-v1.0.0-macOS.zip` 与同页的 `SHA256SUMS.txt`。在下载目录用 macOS 的 `shasum -a 256` 或 Windows 的 `Get-FileHash -Algorithm SHA256` 计算 ZIP 摘要并逐字比对对应文件名的记录。校验不一致时停止。

解压后检查 `english-word-pronouncer/SKILL.md`，将整个 `english-word-pronouncer` 文件夹按所用 AI 工具的方式安装。升级前备份原目录和配置。重新加载技能，确认能按名称调用。如需回退，停用新版并恢复备份。安装技能本身不会运行具体业务。

## 验收示例

> 请用示例词 apple 生成美音、英音和慢速三段发音。

在 Mac 上实际合成三段语音，检查 WAV 数据和 HTML 脚本。未逐一验证各 AI 工具的内嵌播放。

## 复制到 AI 对话框

> 请从 GitHub 仓库「chenshao1998/english-word-pronouncer」下载最新正式版的完整 Skill 包，核对 SHA256SUMS.txt 后阅读 SKILL.md，检查兼容性及权限，按当前工具支持的方式正式安装，保留已有配置。验证识别结果并报告版本和用法。只安装技能，不执行实际任务。无权限或校验失败时请停止并说明原因。

## 核心特性

- **极简直出体验**：跳过冗长音标列表，直接呈现可点击发声的交互式卡片 + 1–2 句精炼补充说明。
- **多维度合成语音**：基于 macOS 系统 `say` + `afconvert` 自动合成美音、英音、慢速逐音节拼读、常用搭配/全称以及次常见读音对比。
- **音频内嵌**：脚本自动裁剪静音并将音频压缩为 4-bit IMA ADPCM 嵌入单文件 HTML，使用 Web Audio API 直接解码播放（附 WAV Blob 兜底），不依赖外部音频 CDN 或特殊编解码器。
- **实时声波与音节高亮**：基于真实音频采样绘制动态声波条，播放时同步高亮当前发音音节，并自动适配亮色/暗色主题。

## 目录结构

```text
english-word-pronouncer/
├── SKILL.md                           # Skill 主说明与触发规范
├── scripts/
│   └── build_pronunciation_widget.py  # 语音合成、静音裁剪、IMA ADPCM 编码与 HTML 渲染脚本
├── resources/
│   └── widget_template.html           # 交互式播放器模板（样式需联网）
├── README.md
└── agents/openai.yaml
```

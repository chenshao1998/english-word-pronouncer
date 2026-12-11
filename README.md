# English Word Pronouncer Skill（英语单词朗读 Skill）

一个适用于 Antigravity / AI Agent 的英语单词与技术术语发音 Skill。输入任意英文单词或术语（如 `Colab`、`Nginx`、`Kubernetes`），即可在对话中直接渲染可点击播放的真人级发音卡片，支持实时声波可视化与简短补充说明。

## 核心特性

- **极简直出体验**：跳过冗长音标列表，直接呈现可点击发声的交互式卡片 + 1–2 句精炼补充说明。
- **多维度真人级语音**：基于 macOS 系统 `say` + `afconvert` 自动合成美音、英音、慢速逐音节拼读、常用搭配/全称以及次常见读音对比。
- **零外链、高兼容**：脚本自动裁剪静音并将音频压缩为 4-bit IMA ADPCM 嵌入单文件 HTML，使用 Web Audio API 直接解码播放（附 WAV Blob 兜底），不依赖外部音频 CDN 或特殊编解码器。
- **实时声波与音节高亮**：基于真实音频采样绘制动态声波条，播放时同步高亮当前发音音节，并自动适配亮色/暗色主题。

## 目录结构

```text
英语单词朗读skill/
├── SKILL.md                           # Skill 主说明与触发规范
├── scripts/
│   └── build_pronunciation_widget.py  # 语音合成、静音裁剪、IMA ADPCM 编码与 HTML 渲染脚本
├── resources/
│   └── widget_template.html           # 自包含交互式发音播放器模板
├── README.md
└── .gitignore
```

## 安装方法（macOS）

将本仓库复制到全局 Skill 目录（命名为 `english-word-pronouncer`）：

```bash
mkdir -p ~/.gemini/config/skills
cp -R . ~/.gemini/config/skills/english-word-pronouncer
chmod +x ~/.gemini/config/skills/english-word-pronouncer/scripts/build_pronunciation_widget.py
```

## 使用方式

在 Antigravity 新对话中直接输入任意英文单词或技术术语并询问读法即可自动触发，例如：

- `colab怎么读，要求有发音`
- `nginx 怎么发音`
- `读一下 kubernetes`
- `how to pronounce vite`

## 运行环境要求

- macOS（依赖系统内置 `say` 与 `afconvert`）
- Python 3（仅使用标准库，无需安装第三方依赖）

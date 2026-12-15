# Obsidian Memory

把 Codex 的项目进度写进本地 Obsidian。下次开新对话，直接问上次改了什么、哪些测试通过了、还有什么没做。

[English](README.en.md) · [下载完整包 v1.1.0](https://github.com/zjh989/obsidian-memory/releases/download/v1.1.0/Obsidian-Memory-v1.1.0.zip)

| 你想做什么 | 下载哪个包 |
| --- | --- |
| 保存项目进度、跨会话查笔记、导入 ChatGPT 历史记录 | [Windows Skill](https://github.com/zjh989/obsidian-memory/releases/download/v1.1.0/Obsidian-Memory-Skill-v1.1.0.zip) |
| 自动保存 ChatGPT 网页上已加载的问答原文 | [Edge / Chrome 扩展](https://github.com/zjh989/obsidian-memory/releases/download/v1.1.0/Obsidian-Chat-Capture-v2.3.1.zip) |

两个组件可以单独使用。只想保存网页聊天，直接看[扩展安装](#安装浏览器扩展)。

## 在 Codex 里怎么用

结束工作时输入：

> $obsidian-memory 记录今天单位换算工具的改动、测试结果和待办。

下次打开新对话时输入：

> $obsidian-memory 只查不写。单位换算工具上次做到哪了？给我对应的笔记路径。

## 安装 Skill

需要 Windows、Python 3.11+ 和支持本地 Skill 的 Codex。先在 Obsidian 中打开一次目标笔记库。

1. 解压后找到包含 `SKILL.md` 的文件夹，在这里打开 PowerShell。
2. 首次安装时，将 `example.json` 复制为 `local.json`。把下面的路径换成自己的。用正斜杠可以免去转义。

~~~json
{
  "vault": "D:/Notes",
  "state": "D:/MemoryState",
  "projects": {}
}
~~~

`vault` 是笔记库，`state` 用来存索引和备份，必须放在笔记库外。要跟踪项目文件变化，按 [操作手册](skills/obsidian-memory/GUIDE.md) 配置 `projects`。

3. 运行 `python -B memory.py -c local.json help`，确认显示的是目标笔记库。
4. 运行 `python -B install.py local.json`，重启 Codex，输入 `$obsidian-memory 帮助`。

## 安装浏览器扩展

1. 解压扩展，在 Edge 或 Chrome 的扩展管理页开启开发者模式，点击“加载已解压的扩展程序”，选择包含 `manifest.json` 的 `om-web` 文件夹。
2. 在笔记库中新建 `00-Inbox/ChatGPT-Web`，点击扩展图标，选择并授权这个文件夹。
3. 刷新 ChatGPT 网页，完成一轮问答，保持页面可见约 10 秒，检查文件夹里是否出现 `chat-*.md`。

**扩展会保存聊天原文和链接。** 打开敏感对话前，请在扩展里暂停采集。Skill 的“只查不写”不会暂停扩展。扩展无法直接读取桌面客户端的普通聊天。

## 卸载与排障

在原安装包的 Skill 目录运行 `python -B install.py local.json --remove`。笔记、配置和备份会保留。扩展在浏览器中单独移除。

[操作手册](skills/obsidian-memory/GUIDE.md) · [扩展排障](om-web/README.md) · [隐私说明](SECURITY.md) · [开发日志](docs/DEVELOPMENT.md) · [更新记录](CHANGELOG.md)

© 2026 zjh989 · [MIT 许可证](LICENSE) · 商标、品牌标识和宣传素材除外。

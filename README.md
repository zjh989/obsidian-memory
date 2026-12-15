# Obsidian Memory

让下一次对话从上次的工作继续。把项目版本、改动、测试证据和待办写进自己的 Obsidian 仓库，再从 Markdown 中查回原始依据。

**Windows · Python 3.11+ · 标准库 · 可选 Edge / Chrome 扩展**

[English](README.en.md) · [操作手册](skills/obsidian-memory/GUIDE.md) · [开发日志](docs/DEVELOPMENT.md) · [隐私说明](SECURITY.md) · [更新记录](CHANGELOG.md)

## 一个使用场景

> 这是一个模拟项目。请记录单位换算工具 v1 的进展，三组单元测试通过，界面还没有测试。

在新会话中输入以下请求。

> $obsidian-memory 只查不写。上次单位换算工具测到了哪一步？列出版本、测试范围、未完成事项和笔记位置。

期望能找到 v1、三组单元测试和界面待测，并且能打开对应笔记核对。项目记录由助手根据当次可见证据整理，自动触发取决于宿主和权限。

| 需要保存什么 | 使用哪个组件 | 写到哪里 |
| --- | --- | --- |
| 工作摘要、项目文件变化、修正依据与待办 | [本地 Skill](skills/obsidian-memory/SKILL.md) | 收件箱、项目档案、工作日志等 |
| 指定历史会话 | 同一 Skill 的 preview → import → queue | 按导出内容写入，再分批提炼 |
| 浏览器已加载的问答原文 | [可选扩展](om-web/README.md) | 单独授权的 ChatGPT-Web 目录 |

三种来源之间没有统一去重。只需要记录工作成果时，可以只装 Skill。

## 快速开始

先下载并解压整个仓库，或克隆到本机。在 Obsidian 中新建一个空白测试库，打开一次，使其包含 .obsidian。准备一个独立的状态目录，避免放在笔记库或本源码目录内。Git 仅用于记录项目版本信息和相关测试。

在仓库根目录打开 PowerShell。首次配置时执行以下命令，已有 local.json 请直接编辑。

~~~powershell
Set-Location .\skills\obsidian-memory
if (!(Test-Path .\local.json)) { Copy-Item .\example.json .\local.json }
notepad .\local.json
~~~

将 vault 改为测试库绝对路径，state 改为状态目录，projects.demo 改为允许检查的项目目录。无需项目基线时可将 projects 设为 {}。JSON 中的 Windows 反斜杠须写成双反斜杠。保存后核对 help 显示的路径，再用 probe 创建、回读并删除随机测试文件。

~~~powershell
python -B memory.py -c local.json help
python -B memory.py -c local.json probe
python -B install.py local.json
~~~

安装到用户主目录下的 .agents/skills/obsidian-memory。默认不改全局规则。安装器保留已有配置，遇到不同版本的受管代码会停止。更换仓库时也要核对安装目录内的 local.json。重新打开支持本地 Skill 的宿主，输入 `$obsidian-memory 帮助`。未自动识别时，可明确要求助手读取安装目录中的 SKILL.md。

## 验证与卸载

在源码根目录运行，测试使用临时目录。扩展测试使用 Node.js 24 和模拟浏览器接口。

~~~powershell
python -B skills/obsidian-memory/tests.py -v
Push-Location om-web
node test.cjs
node integration.cjs
Pop-Location
~~~

卸载时进入源码的 skills/obsidian-memory，运行 `python -B install.py local.json --remove`。笔记、配置和备份保留。浏览器扩展需在扩展管理页单独移除。

## 使用边界

- 浏览器扩展会保存可见聊天原文和链接，敏感聊天前请单独暂停扩展。桌面客户端普通聊天没有直接采集功能。
- task.json 是合成的科研测试样例，测试依赖其中的字段。请复制到状态目录后修改。通用项目可省略实验字段，代码对示例 YIG 项目保留专用目录规则。
- 提交问题时请提供版本、复现步骤、期望与实际结果，仅附合成数据。请勿上传笔记库、配置或对话导出。

## 许可证

Copyright (c) 2026 zjh989

本项目的 Skill、浏览器扩展、测试及配套文档采用 [MIT 许可证](LICENSE)。允许商业使用、修改和再分发。分发软件副本或实质性部分时，请保留版权声明和许可声明。项目商标、品牌标识及宣传素材不在授权范围内。

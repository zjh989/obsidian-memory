# Privacy and reporting / 隐私与问题反馈

The vault, state directory and browser captures can contain private data. Keep them out of Git. Report issues using synthetic examples only.

| 位置 | 可能保存的内容 | 建议 |
| --- | --- | --- |
| 笔记库 | 摘要、原文、来源、项目路径、待办 | 检查同步范围和共享对象 |
| 状态目录 | 索引、基线、草稿、备份和冲突建议 | 置于私有目录，单独管理备份 |
| 扩展授权目录 | 对话标题、链接、原文及页面结构诊断 | 仅授权 ChatGPT-Web，敏感聊天前暂停 |

Skill 的只读或暂停指令不会关闭扩展。网页删除聊天后本地副本仍保留。脚本的模式匹配不能识别所有隐私。助手检索时可能将笔记片段带入当前模型上下文。

扩展在 chatgpt.com 注入内容脚本，使用 storage 保存状态，通过用户选择的文件夹写入。临时聊天的跳过依赖网址标记。不要依赖页面识别保护机密信息。

如发现问题，请先暂停相关组件。请勿在公开 Issue 中粘贴密钥、真实路径、原始诊断文件或截图中的私人信息。

# Windows 快速开始

需要 Python 3.11+，有 Git 时读取项目状态。无需服务、额外 API 或模型。进入源码目录，复制 example.json 为 local.json，改为已授权的绝对路径。仓库需存在 .obsidian，状态目录单独专用。上海按 UTC+8，其余时区需系统有 zoneinfo。仅首次部署到允许写入的主机时执行 python -B install.py local.json --rules，写入个人 .agents/skills，空白全局规则文件先备份再追加。已有非空全局文件请人工核对，可省略 --rules。重启宿主检查是否列出 $obsidian-memory，无法发现时显式让助手阅读 SKILL.md 或使用下列命令。

## 读取 → 当前归档 → 新会话检索

同一对话中每个项目首次需要历史信息时用 $obsidian-memory 检索一次，后续复用。用户要求回顾、需要最新记录或上下文不足时再补查。普通聊天和无需历史的新任务跳过检索。这是助手的调用约定，命令行每次显式查询仍会读盘。

- 用 `python -B memory.py search GST --brief` 查看最多三条摘要。若有截断、历史命中或需要确认实验条件，按需查原文。
- 用 `python -B memory.py archive 任务.json --mode important --verify` 一次核对任务笔记、项目总览和当日日志。确认任务标识及 `verified=3`，即使写入数为零也应核验。

- $obsidian-memory 帮助 / 读取 GST 8 nm 对应 python -B memory.py help / python -B memory.py search GST "8 nm"。仅查询可省略归档步骤。手工笔记也可搜索。索引为可重建映射，检索直接读盘。check 查重复 id、受管区冲突和双链，index 重建，daily 日报，todo 查待办。
- 当前归档、项目归档、更新、修正、关联均用 python -B memory.py archive 任务.json。复制 task.json 到状态目录再填写，勿把模拟样例直接写入真实库。项目开始先 python -B memory.py base demo 模拟任务。没有项目时删除 root 和 files。项目相对路径须在配置根目录下。无基线不归因。记录 goal、version、details（问题、输入、依据、输出、依赖、运行与测试命令、结果及限制），模拟、软件、硬件分列。文稿列版本、引用和改动，动画列工程、脚本、渲染参数与视频。云端成果仅注明引用和有效范围。
- 任务摘要默认 task_summary，逐条可见时 coverage 设 visible_excerpt，messages 为按序的 role 和 text 对象数组。未知链接不填。保持 project/topic/sample/batch/substrate/thickness/model/direction 一致；非实验任务用独立 topic，跨批次用 links 字符串数组指定已有相对 md 路径。修正同时填 old、basis、summary，按最新有依据的记录判断，旧版只供追溯。别名 aliases 和标签 tags 为数组。只提交新增待办，人工勾选导致冲突时核对 suggestions 后人工处理，勿重置勾选。
- YIG 核查样品、衬底晶向、厚度、角度基准、面内外、设定场与高斯计、读电流与脉冲、本征与有效常数、符号单位。details 分列原话和范围、测量与输入列、预处理、模型假设、拟合窗口与误差、坐标与单位制、文献题名和 DOI 或页码、假设与反例、排除依据、验证方法。未知注明未知。多个候选先询问。
- “暂停归档”“只查不写”“这次不记录”立即生效，脚本可加 --mode pause / readonly / ordinary。恢复后只处理新内容。新会话查询时核对实际笔记，勿把历史段落当作最新判断。

## 历史

python -B memory.py preview 导出.zip 分卷.json --title GST --since 2026-01-01

核对隐私和数量后将 preview 换为 import，支持 --until、--keyword、--cid，明确授权整包才加 --all。--limit 10 分批，resume 带相同文件与筛选重新扫描，依笔记事件跳过成功项。按导出顺序从旧到新提供，缺项不删除。仅支持 conversations*.json 中 mapping 结构，单成员上限 64 MiB，过大请按完整会话拆成多个 JSON 数组。原文只存可解析的用户与助手文本，不复制附件。queue 显示待提炼路径与事件，逐批读原文再归档。会话模型可能看到所选片段；脱敏仅覆盖常见模式，导入前自行复核范围。仓库同步可能传播内容。无实时监听或跨端自动抓取。

## 恢复和卸载

冲突先核对状态目录 suggestions、backups 及当前笔记，备份按 id 和内容摘要保存，手工比较后恢复，勿直接回滚。异常中断确认无写进程后才能清理状态目录 write.lock，原输入重跑。设置或索引丢失可重新配置后 index。卸载从源码目录运行 python -B install.py local.json --remove，保留配置、修改过的文件、笔记与备份。临时验收运行 python -B tests.py。

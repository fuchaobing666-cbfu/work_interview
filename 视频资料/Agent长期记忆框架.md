# 视频资料：让 Agent 拥有永久记忆（腾讯开源长期记忆框架）

## 视频元数据

| 字段 | 内容 |
| --- | --- |
| 标题 | 让 agent 拥有永久记忆！ |
| 作者 | Chocolarte |
| 平台 | 抖音 |
| 分享短链 | https://v.douyin.com/DH1E-z7WpEg/ |
| 标签 | #GitHub #开源项目 #编程干货 #开源工具 #学习干货 |

## 视频口播稿（原文，已整理）

> 让 Agent 记忆共享。大的来了，就在前不久，腾讯开源了一款专为 AI Agent 提供长期记忆的框架，在 GitHub 直接脱颖而出，已经拿下了 3 万的 star。它不是把聊天记录一股脑塞进向量库，而是采用分层的记忆方式。L0 保存原始对话，L1 提炼出事实和关键信息，L2 整理成具体场景下的经验，L3 再沉淀成长期画像。Agent 平时优先调用整理好的高层记忆，需要具体细节时再回查底层内容，减少无效信息占用上下文，同时保留重要细节。除了对话记忆，它还可以把做事方法沉淀成 Skill，把项目文档整理成 Wiki，把代码关系构建成 CodeGraph，再按照不同 Agent 的任务和权限进行分配。它支持本地部署，也能让多个 Agent 连接到同一个 Memory Server，交给下一个 Agent 接着用。

## 项目核实信息（来自腾讯云官方文档，非视频口播）

> 视频未点名项目名称。经与腾讯云官方资料交叉核实，视频描述的「L0–L3 分层 + Skill/Wiki/CodeGraph 四类资产 + 多 Agent 共享 Memory Server」对应项目为 **TencentDB Agent Memory**（腾讯云数据库团队开发，MIT 协议开源）。

### 项目身份
- **项目名**：TencentDB Agent Memory
- **官方仓库**：https://github.com/TencentCloud/TencentDB-Agent-Memory （另有一篇官方文章写作 `Tencent/TencentDB-Agent-Memory`，以仓库实际路径为准）
- **开发方**：腾讯云数据库（NoSQL）团队
- **接入方式**：OpenClaw 插件、Hermes Gateway（Docker）；提供 TypeScript / Python SDK；架构含 Memory Core（资产事实源）、Memory Hub（Panel + Knowledge）、Memory Proxy（召回/编排/权限/Token 预算/审计）

### 四层记忆结构（与视频 L0–L3 对应）
| 层级 | 官方命名 | 内容 |
| --- | --- | --- |
| L0 | 原始对话层 | 全量保留每一轮交互 |
| L1 | 原子记忆层 | 自动提取事实、偏好、约束、阶段结论 |
| L2 | 场景归纳层 | 按任务自动聚合 |
| L3 | 用户画像层 | 持续蒸馏出稳定的长期画像 |

层与层之间通过「提取 → 聚合 → 蒸馏」管道连接，任何一层可独立升级或替换。

### 四类记忆资产（与视频 Skill/Wiki/CodeGraph 对应）
| 资产 | 主要存储 | 典型问题 |
| --- | --- | --- |
| Chat Memory | 任务背景、关键决策、约束、过程 finding | 以前发生过什么？ |
| Wiki | 项目文档、PRD、接口说明、运维手册、知识索引 | 当前有效知识在哪里？ |
| CodeGraph | 符号、文件、函数、调用链、影响范围 | 代码之间怎么关联？ |
| Skill | 团队 SOP、工具链、检查项、可复用步骤 | 这类工作通常怎么做、怎么验证？ |

### 官方评测数据（公开 benchmark）
- **PersonaMem**（长期记忆）：准确率 48% → 76%，相对提升约 59%；
- **WideSearch**（短期记忆）：成功率 33% → 50%（+51.52%），Token 消耗 221.31M → 85.64M（−61.38%）；
- **SWE-bench**：成功率 58.4% → 64.2%，Token −33.09%；
- **AA-LCR**：成功率 44.0% → 47.5%，Token −30.98%。

### 注意区分（避免混淆）
- 腾讯另有 **混元 Hy-Memory 2.0**（2026-10-16 发布，模型 / 框架 / 应用三层：Hy-Memory-30B-A3B、Hy-Memory Engine、MemHub），与本项目不是同一个；
- 视频口播的「3 万 star」未在官方文档核实到具体数字，**star 数以 GitHub 仓库实际为准**。

## 记录备注

- 此条同时属于 Agent 长期记忆主题，对应面试问答见 `面试问答/Agent长期记忆怎么设计.md`；
- 视频为第三方开源项目介绍，选型与部署前建议自行核对官方仓库最新状态、许可证与适用场景。

# AstrBot Minecraft Research

> 为 AstrBot 提供按群启用、基于正文证据的 Minecraft 原版、模组与整合包资料检索能力。

## 项目概述

本项目是 AstrBot 插件，主要用户是部署 AstrBot 的管理员和需要 Minecraft 攻略支持的群聊成员。插件仅对 `enabled_group_ids` 中的群组生效：它向 LLM 请求注入助手提示词和三个检索工具，并可把最终回复转换为 QQ 纯文本。

核心原则是“正文优先”：搜索结果只用于发现页面，不能直接支撑答案。原版资料来自中文或英文 Minecraft Wiki 正文；模组及整合包资料必须来自经过确认并加入白名单的官方项目文档正文。

## 技术栈

- 语言：Python 3.12+
- 框架：AstrBot 4.26.3+（4.x）
- 异步 HTTP：aiohttp
- 配置：AstrBot `_conf_schema.json`
- 环境与依赖：uv、`pyproject.toml`、`uv.lock`、`requirements.txt`
- 测试：pytest、pytest-asyncio
- 格式化与静态检查：Ruff 0.15.22
- 版本控制：Git

## 目录结构

```text
.
├── .agents/skills/astrbot-plugin-minecraft-research-development-guide/
│   └── SKILL.md                    # AI 开发任务的执行流程
├── minecraft_research/
│   ├── __init__.py                 # 核心包声明
│   ├── access.py                   # 群组启用规则
│   ├── constants.py                # Wiki 端点、超时和内容限制
│   ├── prompts.py                  # 助手提示词与工具名
│   ├── html_text.py                # HTML 可见正文提取
│   ├── plain_text.py               # QQ 纯文本转换
│   ├── wiki.py                     # Minecraft Wiki 查询服务
│   └── official_pages.py           # 官方资料校验与读取服务
├── skills/minecraft-guide-research/
│   └── SKILL.md                    # 插件向 AstrBot 提供的业务检索规则
├── tests/                          # 按模块职责组织的单元测试
├── _conf_schema.json               # WebUI 配置项及默认值
├── main.py                         # AstrBot 入口、Handler 和服务编排
├── metadata.yaml                   # 插件名称、版本、作者和仓库信息
├── pyproject.toml                  # uv、pytest、Ruff 与开发依赖
├── requirements.txt                # AstrBot 插件安装器读取的运行依赖
└── README.md                       # 用户安装、配置和开发说明
```

## 模块索引

### `main.py`

- `MinecraftResearchPlugin`：唯一的 AstrBot 适配层，创建核心服务并持有配置。
- `_is_enabled_group`：把事件与配置转换为核心访问策略的输入。
- `apply_minecraft_assistant`：幂等注入系统提示词与工具。
- `enforce_qq_plain_text`：处理 AstrBot 消息组件，并委托纯文本转换函数。
- 三个 LLM 工具 Handler：保留 AstrBot 工具契约，负责访问控制、服务调用和 JSON 序列化。

`main.py` 不得实现 HTTP 请求、HTML 解析、域名匹配或 Markdown 正则。插件类和带装饰器的 Handler 必须留在入口层。

### `minecraft_research/`

- `access.py`：纯函数 `is_group_enabled`，统一规范化群号和启用列表。
- `constants.py`：外部端点、User-Agent、超时、下载上限和正文上限。
- `prompts.py`：提示词标记、工具名称和小小夏系统提示词。
- `html_text.py`：`VisibleTextParser` 与 `extract_visible_text`，不依赖网络和 AstrBot。
- `plain_text.py`：`remove_common_markdown`，只负责字符串转换。
- `wiki.py`：`MinecraftWikiService`，负责 MediaWiki 请求、结果映射和 Wiki 错误状态。
- `official_pages.py`：`OfficialPageService`，负责域名策略、重定向复检、限量下载、媒体类型判断和正文提取。

依赖方向必须保持为 `main.py -> minecraft_research`。核心包内部允许服务依赖常量和纯文本模块，但任何核心模块都不得导入 `main.py` 或 AstrBot。网络服务通过注入的告警回调使用 AstrBot logger。

### 配置与元数据

- `_conf_schema.json` 是配置事实来源。配置键、类型、默认值或提示发生变化时，同步更新 README。
- `metadata.yaml` 是 AstrBot 识别插件和展示版本信息的事实来源。发布版本时同步更新其 `version` 与 `pyproject.toml` 版本。
- `requirements.txt` 仅包含 AstrBot 安装插件时需要的额外运行依赖。
- `pyproject.toml` 同时声明运行依赖和开发依赖。运行依赖变更时必须与 `requirements.txt` 保持一致。

### Skills

- `skills/minecraft-guide-research/SKILL.md` 是运行时业务规则，只在系统提示存在 `<minecraft_research_plugin_enabled>` 时使用。
- `.agents/skills/.../SKILL.md` 是开发代理指南，不会作为插件业务 Skill 加载。

## 复用优先级

1. 修改前使用搜索定位 `minecraft_research/` 中已有的策略、服务和文本函数。
2. Wiki 端点与网络限制统一复用 `constants.py`；工具名与提示词统一复用 `prompts.py`。
3. 群组范围由 `access.is_group_enabled` 处理，入口只负责提取事件和配置值。
4. HTML 正文提取扩展 `html_text.py`，QQ 文本转换扩展 `plain_text.py`。
5. Wiki 行为扩展 `MinecraftWikiService`，官方来源行为扩展 `OfficialPageService`。
6. 只有 AstrBot 特有的事件、组件、装饰器和 JSON 工具边界可以放在 `main.py`。
7. 只有现有职责无法清晰扩展时才新建模块；新建后更新模块索引和依赖方向说明。

## AstrBot 开发规范

- 插件入口文件保持为 `main.py`，插件类继承 `Star`。
- Handler 与装饰器注册的 LLM 工具必须定义在插件类中，前两个参数保持为 `self` 和 `event`。
- `main.py` 保持为薄适配层，核心包禁止依赖 AstrBot，禁止出现反向导入和循环依赖。
- 使用 AstrBot 的 logger；禁止以标准库 `logging` 替代。
- 网络请求必须异步，使用 `aiohttp` 或 `httpx`，禁止使用 `requests`。
- LLM 工具 docstring 会参与参数 Schema 生成，签名、类型与说明必须一致。
- 对网络错误、超时、无正文、不支持的媒体类型和越界输入返回稳定的结构化结果。
- 持久化数据必须写入 AstrBot 数据目录，不得写入插件源码目录。
- 不得削弱 HTTPS、域名白名单、重定向复检、下载上限和正文长度上限。
- 新功能必须包含与风险匹配的测试，并在 AstrBot 本体中验证运行时集成。

## 开发流程

1. 阅读 `README.md`、`main.py`、`minecraft_research/`、`_conf_schema.json`、`metadata.yaml` 和两个 Skill。
2. 搜索已有实现和复用点，确认涉及的事件回调、工具契约及安全边界。
3. 制定最小范围方案；涉及依赖、配置或公共返回结构时列出所有同步点。
4. 实现代码和测试，保持异步 I/O、结构化错误与群组隔离。
5. 执行 `uv run ruff format .`、`uv run ruff check .`、`uv run pytest`。
6. 涉及事件、配置或消息链时，在 AstrBot WebUI 重载插件并完成集成验证。
7. 按文档同步规则更新说明后再提交。

所有 Python 测试、Ruff 检查和项目运行命令必须通过 uv 执行。

执行创建或修改文件、安装依赖、测试、运行、构建、部署、数据库操作、Git 提交或推送前，必须遵循当前用户、宿主环境及更高优先级指南的确认要求。

## 测试策略

- 纯函数和解析逻辑使用快速单元测试，覆盖正常输入、空输入、异常标记和边界条件。
- 网络工具应模拟 HTTP 响应，不在单元测试中依赖真实外网。
- 域名白名单、重定向和下载大小限制属于安全行为，修改时必须添加回归测试。
- 事件装饰器、LLM 工具注册、消息链和 WebUI 配置需要 AstrBot 集成测试。
- 测试不得包含真实群号、令牌、Cookie、私有地址或其他敏感信息。

## 文档同步规则

以下变化必须检查并更新 `README.md`、本文件和项目开发指南 Skill：

- 新增、删除或重命名模块、Handler、LLM 工具或配置项。
- 修改工具参数、返回 JSON、证据规则、安全边界或群组启用逻辑。
- 修改 Python/AstrBot 版本、依赖、uv、pytest、Ruff 命令或发布流程。
- 修改目录结构、功能入口、公共常量职责或集成验证方式。

代码与文档冲突时以当前代码为事实来源，但同一变更中必须修正文档。新增公共能力时，在模块索引中记录用途、输入输出、适用场景和限制。

## 安全与风险

- 不在代码、测试、文档或提交中保存密钥、令牌、Cookie、真实群号或内部网址。
- `allowed_domains` 只接收已从官方项目入口确认的域名，不允许通过扩大白名单绕过来源核验。
- 修改网络访问、重定向、内容解析和提示词注入逻辑时，优先评估 SSRF、超量下载、提示注入和跨群影响。
- 依赖安装、破坏性操作、部署和 Git 写操作必须先确认影响范围；不得提交 `.venv`、缓存、日志或本地配置。

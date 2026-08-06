# AstrBot Minecraft Research

一个面向 AstrBot 的 Minecraft 资料检索插件。插件可按群启用“小小夏”助手，为 LLM 注入证据优先的回答规则，并提供 Minecraft Wiki 搜索、Wiki 正文读取和模组官方资料正文读取工具。目标群的最终回复可自动转换为适合 QQ 的纯文本。

## 功能

- 仅对配置的群组注入助手提示词和工具，避免影响其他会话。
- 搜索中文或英文 Minecraft Wiki，并强制在回答前读取页面正文。
- 回答获取方式时从零生存视角补齐特殊生物、结构、稀有来源等关键前置，并在常识级基础操作处停止。
- 从管理员配置的 HTTPS 域名白名单读取模组或整合包官方资料。
- 限制下载大小、正文长度和重定向目标，降低不受控网页读取风险。
- 将目标群的常见 Markdown 回复转换为 QQ 纯文本。
- 随插件提供 `minecraft-guide-research` Skill，约束原版、模组和整合包问题的证据门槛。

## 环境要求

- Python 3.12 或更高版本
- AstrBot 4.26.3 或更高的 4.x 版本
- [uv](https://docs.astral.sh/uv/)

AstrBot 运行插件时会读取 `requirements.txt` 安装运行时依赖；开发环境由 `pyproject.toml` 和 `uv.lock` 管理。请提交并维护 `uv.lock`，不要将 `.venv` 提交到版本库。

## 获取项目

常规 AstrBot 插件开发建议将仓库克隆到 AstrBot 的插件目录：

```bash
cd AstrBot/data/plugins
git clone <repository-url> astrbot_plugin_minecraft_research
cd astrbot_plugin_minecraft_research
```

仓库也可以克隆到任意目录进行独立的格式化、静态检查和单元测试。只有加载、事件回调和实际消息链行为需要在 AstrBot 本体中进行集成验证。

## 初始化开发环境

```bash
uv sync --group dev
```

该命令根据 `pyproject.toml` 和 `uv.lock` 创建项目级 `.venv`，安装 AstrBot、pytest、pytest-asyncio、Ruff 以及运行时依赖，不会使用或污染 Conda `base` 环境。

依赖发生变化后执行：

```bash
uv lock
uv sync --group dev
```

新增运行时依赖时，必须同时更新 `pyproject.toml` 的 `project.dependencies` 与 `requirements.txt`；仅供开发使用的依赖只加入 `dependency-groups.dev`。

## 开发检查

```bash
uv run ruff format --check .
uv run ruff check .
uv run pytest
```

需要自动格式化时执行：

```bash
uv run ruff format .
```

提交代码前应确保上述三项检查全部通过。单元测试不会替代 AstrBot 内的集成测试；涉及事件装饰器、消息链、LLM 工具注册或 WebUI 配置时，还应在 AstrBot 中重载插件并验证实际行为。

## 安装与调试

1. 将仓库放在 `AstrBot/data/plugins/astrbot_plugin_minecraft_research`。
2. 按 AstrBot 官方文档启动 AstrBot。
3. 在 WebUI 的插件管理页面确认插件已加载。
4. 修改代码后，在插件管理菜单中选择“重载插件”。
5. 在插件配置中填写启用群号和允许访问的官方资料域名。

插件入口必须保持为根目录的 `main.py`，元数据由 `metadata.yaml` 提供，配置项由 `_conf_schema.json` 声明。不要把持久化数据写入插件目录；如后续需要持久化，应使用 AstrBot 提供的数据目录能力。

## 配置

| 配置项 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `enabled_group_ids` | 字符串列表 | `[]` | 启用插件的群号。未启用群不会注入提示词，也不会获得三个检索工具。 |
| `enforce_plain_text` | 布尔值 | `true` | 将目标群的 LLM 回复转换为 QQ 纯文本。 |
| `allowed_domains` | 字符串列表 | 见 `_conf_schema.json` | 允许读取正文的官方资料域名，支持其子域名。 |

`allowed_domains` 是安全边界。只应加入由模组作者、整合包作者或官方项目入口明确链接的文档域名，不要为了绕过限制加入任意网页、短链接、本地域名或内网地址。

## 项目结构

```text
.
├── .agents/skills/                         # 面向 AI 开发代理的项目指南
├── minecraft_research/                     # 与 AstrBot 解耦的核心实现
│   ├── access.py                           # 群组启用规则
│   ├── constants.py                        # 来源端点和网络限制
│   ├── prompts.py                          # 助手提示词和工具名称
│   ├── html_text.py                        # HTML 可见正文提取
│   ├── plain_text.py                       # QQ 纯文本转换
│   ├── wiki.py                             # Minecraft Wiki 服务
│   └── official_pages.py                   # 官方资料校验与读取服务
├── skills/minecraft-guide-research/        # 随 AstrBot 插件加载的业务 Skill
├── tests/                                  # 单元测试
├── _conf_schema.json                       # AstrBot WebUI 配置 Schema
├── main.py                                 # AstrBot 入口、事件适配与服务编排
├── metadata.yaml                           # AstrBot 插件元数据
├── pyproject.toml                          # uv、pytest 与 Ruff 配置
├── requirements.txt                        # AstrBot 安装器使用的运行时依赖
└── uv.lock                                 # 可复现的开发依赖锁定文件
```

## 分层设计

`main.py` 是唯一依赖 AstrBot 的适配层，负责插件生命周期、事件装饰器、配置读取、消息组件处理和 LLM 工具 JSON 序列化。它不实现 HTTP 请求、正文解析或文本清理。

`minecraft_research/` 是框架无关的核心包：访问策略和文本处理是纯逻辑；`wiki.py` 与 `official_pages.py` 封装异步来源访问，并通过构造参数接收告警回调。核心包不会反向导入 `main.py` 或 AstrBot，因此可以独立测试，也不会形成循环依赖。

新增功能时优先放入职责对应的核心模块，仅把 AstrBot 特有的事件和组件转换留在 `main.py`。如果需要增加新的外部来源，应建立独立服务，不要把请求和解析逻辑写进 LLM 工具 Handler。

## 核心流程

原版问题先由 `minecraft_wiki_search` 发现候选页面，再由 `minecraft_wiki_read` 读取正文。搜索摘要不能作为答案证据。

询问获取方式时，插件提示词要求先说明首次获取，再说明后续量产，并继续核验答案中出现的特殊生物、结构、群系、维度、稀有掉落、专用工具和版本条件。追溯到常见基础材料与常规操作后停止，避免回答过短或无限展开基础常识。

模组或整合包问题应先确认版本、加载器、模组英文名和物品命名空间，再从官方项目入口确认文档地址，最后由 `minecraft_official_page_read` 读取白名单域名下的正文。整合包任务书、脚本、数据包和配置优先于上游模组默认资料。

## AstrBot 开发约定

- 插件类继承 `Star`，事件处理函数放在插件类内，并保留 `self`、`event` 参数。
- `main.py` 保持为薄适配层，核心包不得导入 AstrBot 或入口模块。
- 使用 `from astrbot.api import logger` 或插件 logger，不直接使用标准库 `logging`。
- 网络 I/O 使用 `aiohttp` 或 `httpx` 等异步客户端，不使用 `requests`。
- 异常应在合理边界内处理并记录，不应因单次网络错误导致整个插件崩溃。
- LLM 工具的 docstring 参数名、类型和描述是工具 Schema 的组成部分，修改签名时必须同步更新。
- 功能变更需要测试；提交前使用 Ruff 格式化并通过静态检查。
- 配置、模块职责、公共接口、依赖或开发流程变化时，同步更新 `README.md`、`AGENTS.md` 和项目开发指南 Skill。

## 参考资料

- [AstrBot 插件开发指南](https://docs.astrbot.app/dev/star/plugin-new.html)
- [AstrBot 仓库](https://github.com/AstrBotDevs/AstrBot)
- [uv 文档](https://docs.astral.sh/uv/)
- [Ruff 文档](https://docs.astral.sh/ruff/)

---
name: astrbot-plugin-minecraft-research-development-guide
description: 在 astrbot_plugin_minecraft_research 项目中新增功能、修复问题、重构、理解模块、修改配置、调整 LLM 工具、补充测试或更新文档时使用。
---

# AstrBot Minecraft Research 开发指南

## 触发场景

用户要求在本项目中新增或修改功能、修复缺陷、调整提示词或配置、修改网页读取策略、接入 AstrBot API、增加测试、重构模块或维护文档时，使用本指南。

## 开发前导航

开始修改前必须依次阅读：

1. `AGENTS.md`：项目事实、模块职责、AstrBot 规范和安全边界。
2. `README.md`：对外功能、安装、配置和开发命令。
3. `main.py`：AstrBot 入口、Handler 和服务编排。
4. `minecraft_research/`：框架无关的策略、文本处理和来源服务，以代码为最终事实来源。
5. `_conf_schema.json` 与 `metadata.yaml`：配置和插件元数据。
6. `skills/minecraft-guide-research/SKILL.md`：运行时证据检索规则。
7. `pyproject.toml`、`requirements.txt` 与相关测试：工具链和验证范围。

如果代码与文档冲突，以代码为准，并在同一变更中修正文档。不得根据名称编造不存在的模块或接口。

## 复用规则

修改前先用文本搜索查找相同职责：

- 语言、Wiki 地址和网络限制复用 `minecraft_research.constants`。
- 工具注册名称和系统提示词复用 `minecraft_research.prompts`。
- 群组隔离复用 `minecraft_research.access.is_group_enabled`。
- HTML 提取扩展 `minecraft_research.html_text`，QQ 文本转换扩展 `minecraft_research.plain_text`。
- Wiki 行为扩展 `MinecraftWikiService`，官方资料行为扩展 `OfficialPageService`。
- 返回值延续现有 JSON 状态结构与 `ensure_ascii=False` 行为。

`main.py` 只允许包含 AstrBot 生命周期、事件/工具装饰器、配置适配、消息组件处理和服务编排。核心包不得导入 AstrBot 或 `main.py`。能扩展现有模块时优先扩展；只有扩展会混淆职责、显著增加测试困难或形成独立复用边界时才新建模块。新建公共模块后必须更新 `AGENTS.md` 的目录和模块索引。

## 不可破坏的约束

- 插件仅影响 `enabled_group_ids` 中的群组。
- 原版搜索结果只能用于选页，事实结论必须来自读取到的正文。
- 模组资料必须经过 HTTPS、域名白名单及重定向后域名复检。
- 禁止访问本地或 `.local` 地址；不得通过扩大默认白名单规避来源核验。
- 保留请求超时、最大下载字节数和最大正文字符数。
- 使用异步 HTTP 客户端和 AstrBot logger，不引入阻塞式 `requests` 或标准库 logger。
- LLM 工具 docstring 中的参数名和类型必须与函数签名完全一致。

## 常见任务流程

### 新增或修改 LLM 工具

1. 确认现有工具是否可扩展。
2. 在核心服务中实现输入校验、来源限制和异常状态，在 `main.py` 中只保留 AstrBot 工具契约与 JSON 序列化。
3. 修改工具后同步 `prompts.py`、业务 Skill 和 README。
4. 为输入边界、失败状态和安全限制添加测试。
5. 在 AstrBot 中验证工具注册、注入和实际调用。

### 调整攻略提示词或运行时 Skill

1. 同时检查 `minecraft_research/prompts.py` 与 `skills/minecraft-guide-research/SKILL.md`，避免人设规则和业务规则相互冲突。
2. 获取类回答默认从零生存视角核验首次入口、关键前置和后续量产；不能只验证目标对象的直接来源。
3. 特殊生物、结构、群系、维度、稀有来源、专用工具和版本条件应继续追溯，常见基础材料和常规操作应作为停止边界。
4. 增加提示词契约测试，并用至少一个容易在中间条件处停止的场景检查回答结构。
5. 同步 README 中对用户可见的回答行为说明。

### 调整网页读取

1. 先评估 SSRF、重定向逃逸、响应体过大、编码错误和不支持媒体类型。
2. 复用统一的超时、User-Agent、下载上限和正文截断逻辑。
3. HTML 解析优先扩展 `VisibleTextParser`，不使用正则整体解析 HTML。
4. 单元测试模拟响应，不依赖实时外网。

### 添加配置

1. 在 `_conf_schema.json` 中定义类型、默认值、说明和提示。
2. 在代码中使用兼容旧配置的默认值读取。
3. 更新 README 配置表及 `AGENTS.md` 模块说明。
4. 在 AstrBot WebUI 验证配置展示、保存和重载行为。

### 添加依赖

1. 确认标准库或现有依赖不能满足需求。
2. 运行时依赖同时更新 `project.dependencies` 和 `requirements.txt`。
3. 开发专用依赖只更新 `dependency-groups.dev`。
4. 更新 `uv.lock`，检查许可证、版本范围和 Python 3.12 兼容性。

### 增加测试

1. 纯逻辑直接写单元测试。
2. AstrBot 对象使用最小替身或 fixture，不复制框架实现。
3. HTTP 行为使用模拟响应，覆盖错误和限制分支。
4. 运行 Ruff 和 pytest；运行命令前遵循当前确认机制。

## 验证顺序

```bash
uv sync --group dev
uv run ruff format --check .
uv run ruff check .
uv run pytest
```

需要格式化时先执行 `uv run ruff format .`，再重新执行检查。涉及事件回调、消息链、工具注册或配置 Schema 时，还必须在 AstrBot WebUI 中重载插件进行集成验证。

## 变更同步

新增、修改或删除功能时，必须检查 `AGENTS.md` 和本 Skill。涉及用户行为、安装、配置或命令时同时更新 `README.md`；涉及运行时证据策略时同时更新 `skills/minecraft-guide-research/SKILL.md`。

以下内容变化必须更新指南：模块职责、公共 API、工具参数与返回值、目录结构、配置项、依赖、安全边界、验证命令和开发流程。

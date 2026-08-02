---
name: minecraft-guide-research
description: 仅当系统提示中存在 <minecraft_research_plugin_enabled> 标记时使用。使用插件专用工具读取 Minecraft Wiki 或模组官方资料正文，并基于可见证据回答原版、模组与整合包攻略问题；搜索结果、网页标题和链接不能作为证据。没有该标记时不得使用本 Skill 或调用相关工具。
---

# Minecraft 证据检索

仅当系统提示中存在 `<minecraft_research_plugin_enabled>` 标记时执行以下流程；没有标记时立即跳过。本插件会为已配置群自动注入标记、人格规则和工具，不需要用户单独选择本 Skill。

## 原版问题

1. 先调用 `minecraft_wiki_search`。中文问题先使用 `language=zh`；结果不充分时改用英文名称和 `language=en`。
2. 从结果中选择准确页面，再调用 `minecraft_wiki_read` 读取正文。
3. 搜索结果中的标题、网址和摘要只能用于选页，不能支撑答案。
4. 只回答正文明确包含的事实。正文没有支持用户所问结论时，继续换关键词或页面检索；仍无证据就明确无法确认。
5. 获取方式、生成地点、掉落、配方、数值和版本差异不得依靠模型记忆补充。
6. `minecraft.wiki` 是社区维护的高质量 Wiki，不是 Mojang 官方网站，不得称为“官方 Minecraft Wiki”。

## 模组与整合包问题

1. 不使用 Minecraft Wiki 回答模组内容。
2. 先确认 Minecraft 版本、加载器、整合包版本、模组英文名和物品命名空间。
3. 普通网页搜索只用于找到 CurseForge、Modrinth 或作者仓库的官方项目入口，不得根据搜索摘要回答。
4. 从官方项目入口确认其 Wiki、Documentation、Homepage、Source 或 Issue Tracker 链接，再调用 `minecraft_official_page_read` 读取正文。
5. 页面域名不在白名单时，先确认其来自官方项目入口，再请管理员加入 `allowed_domains`，不能改用社区页面绕过。
6. 只有实际读取到作者维护或官方项目页链接的正文，才允许据此回答。
7. MC 百科、Fandom、论坛、视频和玩家攻略只能帮助发现名称或归属，不能作为事实证据。
8. 整合包的任务书、KubeJS、CraftTweaker、数据包和配置优先于上游模组默认资料。没有整合包材料时，只能明确标注为模组默认机制。

## 证据门槛

只有同时满足以下条件才能输出事实结论：

1. `minecraft_wiki_read` 或 `minecraft_official_page_read` 返回 `status=ok`。
2. 返回内容包含可读正文，而不只是页面名称或链接。
3. 正文直接支持结论中的对象、动作、地点、条件和版本。

不满足时继续检索或说明资料不足，不得猜测。来源只用于内部核验，用户没有主动询问时无需展示。

## QQ 纯文本输出

使用简短自然的纯文本回答，禁止 Markdown 标题、项目符号、星号、反引号、代码块、表格、引用块和 Markdown 链接。

不要固定使用“结论、做法、注意、来源”等标签。根据问题自由组织语言；需要步骤时可自然分行或使用中文序号。除非用户主动询问，否则不要显示来源名称或网址。

# fenbeitong-contract

一个面向分贝通员工端的通用合同档案录入技能。它指导 Agent 从合同原件提取字段、核对信息、匹配供应商与收款账户、上传附件，并在取得用户确认后提交新增合同。

本仓库是脱敏通用版，不包含任何真实公司主体、人员姓名、审批链、供应商、合同编号、合同金额、银行账户、浏览器登录态或本机路径。

## 仓库内容

    .
    ├── .claude/
    │   └── settings.json
    ├── .codex/
    │   ├── config.toml
    │   └── hooks.json
    ├── hooks/
    │   └── browser_guard.py
    ├── .gitignore
    ├── README.md
    ├── SKILL.md
    └── references/
        └── 分贝通新增合同操作手册.md

## 使用方式

将仓库放到当前 Agent 环境的技能目录中。例如，项目级 Codex 技能可以放在项目的 .agents/skills/ 下：

    mkdir -p <项目根>/.agents/skills
    git clone <仓库地址> <项目根>/.agents/skills/fenbeitong-contract

也可以只复制 SKILL.md 和 references/ 到已有技能目录。不同客户端支持的技能目录可能不同，请以所用客户端的文档为准。

本仓库同时提供项目级浏览器确认钩子。它们只在**本仓库本身作为受信任工作项目打开**时生效；如果把仓库克隆到另一个项目的 .agents/skills/ 下，父项目的 Codex 或 Claude Code 不会自动加载这个嵌套仓库根目录中的 .codex/ 或 .claude/ 配置。

## 项目级浏览器确认钩子

仓库附带一套保守、通用的浏览器确认规则，不包含特定网站、公司或业务流程信息：

- Codex：.codex/config.toml 启用 hooks，.codex/hooks.json 注册 PermissionRequest。
- Claude Code：.claude/settings.json 注册 PreToolUse。
- 共用脚本：hooks/browser_guard.py，只依赖 Python 3 标准库。

匹配范围是 chrome 类 MCP 浏览器工具中的 click、press_key 和 evaluate_script。每次命中时：

- Claude Code 返回 permissionDecision=ask，要求人工确认。
- Codex 不输出自动放行决定，保留原生审批确认。
- 脚本不会根据页面文案推断“安全”并自动放行，因此公开配置中没有业务规则。

使用条件：

- Codex 只对受信任项目加载项目级 .codex/ 配置；新增或变更过的 hooks 需要用 /hooks 检查并信任。请从本仓库根目录启动会话，因为命令使用仓库根相对路径定位 hooks/browser_guard.py。
- Claude Code 使用 CLAUDE_PROJECT_DIR 定位仓库内脚本。
- 如果要把同样的保护用于另一个工作项目，请把 hooks/browser_guard.py 及对应客户端的项目级配置放到那个项目根目录，并按客户端要求完成信任确认。
- 钩子是额外的人工确认层，不能替代用户对操作目标、内容和结果的核对。

## 前置条件

- 可用的 chrome-devtools-mcp 浏览器工具，工具前缀为 mcp__chrome__。
- 能够读取 PDF、图片或进行 OCR 的文件工具。
- 如需启用仓库附带的 hooks，需要本机有 python3。
- 由使用者本人在浏览器中登录分贝通；技能不会索取或代填账号密码、验证码。
- 浏览器 profile、登录态、MCP 私有配置和运行输出由使用方在本机管理，不随仓库分发。

## 安全边界

- 新增合同不等于付款；本技能不发起付款或预付核销。
- 新增供应商以及任何付款相关保存、提交或确认，都必须先取得用户明确同意。
- 关键字段必须来自合同原件或系统已有档案，不根据历史记录猜测。
- 提交合同前展示截图和字段摘要，由用户确认后再提交。
- 仓库内的浏览器确认钩子采用保守策略；不得为了让操作更顺畅而把真实页面文案、审批人、供应商或付款规则写进公开仓库。

## 公开展示与二次开发

- .gitignore 已排除浏览器 profile、环境文件、密钥文件、业务输出、合同附件、本机客户端配置和常见办公文件，并只放行审计过的共享 hook 文件。
- 忽略规则不能替代提交前检查。任何真实凭据、客户资料、合同、账号或人员数据都应保存在受控私有位置。
- 如需适配某个组织，请在自己的私有副本中配置签约主体、审批要求和页面规则，不要把这些真实值贡献回公开仓库。
- 提交更改前，请搜索并确认新增内容不含真实业务数据或个人信息。

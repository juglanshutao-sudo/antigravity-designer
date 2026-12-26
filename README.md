# Antigravity Designer — 纯 Antigravity 原生 UI/UX 设计 Skill（零外部 API）

面向 **Google Antigravity** 自身使用的独立 UI/UX 设计工作流 Skill：无需外部设计 API、无需 API Key、也不依赖外部编程 Agent 派单，直接充分调动 Antigravity 内置的 **`image-generator` 子代理**、**`browser` 实时浏览器子代理**、**独立空上下文 `invoke_subagent` 盲审** 与本地 **`scripts/design_kit.py`** 确定性 QA 工具，跑通从灵感发散到 `9/10+` 截图验收的完整闭环。

> 启发自 `oil-oil/grok-designer` 的跨上下文独立评审思路，并结合双钻石（Double Diamond）方法论与 196 个真实前端站点 QA 复盘提炼而成；是与双端协作版 `codex-designer` / 纯 Codex 版 `codex-designer-standalone` 互不干扰的 Antigravity 原生姐妹项目。

## 核心能力

1. **8 种设计模式 + 红黑榜审美清单（`prompts.md`）**
   - `diverge`（双钻石发散 4 个字体/配色/布局/负空间完全不同的方向，支持 `--seed auto` 隐藏灵感种子）
   - `direction`（艺术指导与设计意象）
   - `html` / `svg`（独立概念稿与纸墨手写字标）
   - `ui` / `ux` / `ui,ux`（视觉层次、任务流、控件选型与全状态反馈评审，汇总时 UX 结构优先）
   - `critique`（空上下文 10 分制工作室盲审，严格按负面清单扣分，**≥ 9/10 过关**）
   - 内置 **负面清单（9 项 AI 默认陷阱）**、**正面清单（10 项人类设计师破局手法）** 与 **中性判定原则**（如暗黑风本身无错，错在「暗黑 + 常规平庸布局」）。
2. **8 大实测工作室流派 & 5 套黄金规格范本（`craft-patterns.md`、`examples/`）**
   - 沉淀经截图目视验证的排版/配色/构图骨架与 7 大真实 CSS/图层防坑（Tailwind v4 `@layer base` 防间距归零、背景 `<video>` 缺 `z-0` 盖死前景、滚字重影、对比度塌陷、`Logoipsum` 占位漏网等）。
   - `examples/` 内含 5 套去品牌化、无私有外链的规格骨架，按需读取、不挤占上下文。
3. **Antigravity 原生多工具闭环**
   - **视觉提质**：主焦点处调用内置 `image-generator` 子代理生成定制插画/透明底视觉或材质纹理，告别纯 CSS 盒子感。
   - **实时验证**：调用内置 `browser` 子代理打开本地页面、等待入场动画稳定、实测交互并截图。
   - **空上下文盲审**：新开只读 `invoke_subagent`（`research`），**仅传截图路径与用户目标**（不传源码与历史对话），避免主会话“在旧方案上雕花”。
   - **三步互证 + 减法收尾 + 人工文案**：主会话按「先截图 → 再查目标/规范 → 再核源码」核实真缺陷；终版删多余说明文案与套娃容器，将关键主标题与按钮文案交由用户亲手定稿。
4. **零依赖本地工具 `scripts/design_kit.py`**
   - `prepare`：打包多文件、截图尺寸、隐藏种子与模式提示词到 `.antigravity-designer/`
   - `validate`：严格校验独立 HTML/SVG 完整性（拦截 `lorem ipsum`、`Logoipsum`、`file://`、Markdown 围栏与非法 XML SVG，支持 `--fix-amp`）
   - `audit`：静态扫描 `.html` / `.css` / `.tsx` / `.jsx` / `.vue` / `.svelte` 的 Tailwind v4 未分层 reset、全屏 `<video>/<canvas>` 漏 `z-0`、占位文案漏网、根路径 `/...` 碎图与缺 `onError` 兜底（含建议级 AI 味信号提示）。

## 目录结构

```text
antigravity-designer/
├── SKILL.md                         # Antigravity Skill 入口指令
├── README.md                        # 项目说明
├── LICENSE                          # MIT License
├── references/
│   ├── prompts.md                   # 8 种设计模式 + 负面/正面/中性审美清单
│   ├── design-methodology.md        # 双钻石 + image-generator + browser + 空上下文盲审闭环
│   └── craft-patterns.md            # 8 大实测流派原型 + 7 大视觉/CSS QA 防坑 + 三步审计法
├── examples/
│   ├── README.md                    # 5 套脱敏黄金规格范本索引（按需读取）
│   ├── 01-obsidian-architectural-grid.md
│   ├── 02-daylight-editorial-serif.md
│   ├── 03-highkey-alabaster-hud.md
│   ├── 04-kinetic-magazine-stagger.md
│   └── 05-tactile-paper-directory-and-cards.md
├── scripts/
│   ├── design_kit.py                # prepare / validate / audit 本地工具
│   ├── design_prompts.py            # 8 大设计模式提示词库
│   ├── install_skill.ps1            # Windows 全局安装脚本
│   └── install_skill.sh             # macOS / Linux 全局安装脚本
└── tests/
    └── test_design_kit.py           # 离线单元测试与隐私/规范扫描
```

## 安装方法

### Windows (PowerShell)

```powershell
git clone https://github.com/juglanshutao-sudo/antigravity-designer.git
Set-Location .\antigravity-designer
powershell -ExecutionPolicy Bypass -File .\scripts\install_skill.ps1
```

默认安装到 `~/.gemini/config/skills/antigravity-designer`。

### macOS / Linux

```bash
git clone https://github.com/juglanshutao-sudo/antigravity-designer.git
cd antigravity-designer
bash ./scripts/install_skill.sh
```

## 常用 CLI 示例

```powershell
$designer = Join-Path $env:USERPROFILE '.gemini\config\skills\antigravity-designer\scripts\design_kit.py'

# 1. 双钻石发散：生成 4 个风格截然不同的方案包（附随机隐藏灵感种子）
python $designer prepare diverge "设计一个极简音频工具首页" --seed auto -o hero-diverge.md

# 2. 空上下文 10 分制盲审：仅传实时截图给干净评审子代理
python $designer prepare critique "按顶级工作室标准盲审首页，目标 >= 9 分" -i .\shot.png -o hero-critique.md

# 3. 校验生成的 HTML 或 SVG 完整性
python $designer validate html .\designs\landing.html
python $designer validate svg .\icons\wordmark.svg --fix-amp

# 4. 静态扫描 Tailwind v4 reset、视频遮挡、占位词与外链兜底
python $designer audit .\src
```

## 在 Antigravity 对话中怎么触发？

安装后直接对 Antigravity 说：

- `用 antigravity-designer 先发散 4 个风格完全不同的首页方向，等我选定后再出 HTML 概念稿并用 browser 预览。`
- `用 antigravity-designer 审计当前前端目录的视觉/CSS 坑，再用 browser 截图并新开空上下文子代理做 10 分制盲审，没到 9 分继续迭代。`
- `按 antigravity-designer 的 02-daylight-editorial-serif 范本做一版落地页，关键视觉用 image-generator 提质，最后做减法并把主文案留给我定稿。`

## 开源协议

MIT License

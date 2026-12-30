# 更新日志 · Changelog

## v2.2.0 (2026-12-30)

**改版 · 2D 建模卡通风景舞台**
- 顶部横幅改为 3 幅原创 2D 建模风卡通风景插画（`assets/chat-window/assets/bg/`，共约 300 KB），按场景类别自动切换：旅途（小飞机 / 热气球 / 云海日出）、日常与校园（咖啡馆小镇 / 绿地长椅）、工作与考试（现代楼宇 / 小桥绿地）。
- 头像两侧由场景主体自然构图，移除旧版简陋椭圆、矩形与堆砌贴纸；头像徽章增加白色描边，底部渐白与对话区自然衔接。

**改版 · 清爽对话界面**
- 移除多邻国式闯关元素：XP / Lv. / 连胜卡片、升级提示、小猫头鹰品牌徽章、厚边立体按钮；改用轻圆角与柔和阴影，侧栏场景标签改为「对话背景」，状态文案与全自动开关状态保持一致。
- 保留全自动语音、开局分支、随时纠音、猜意确认、四维反馈与分支树等全部核心能力。

**文档与发布**
- 同步 `assets/chat-window/index.html`、`SKILL.md`、`README.md`，新增 `RELEASE_NOTES_v2.2.0.md`。
- `node --check` 与无头浏览器端到端验证通过，三类场景背景与对话流程无脚本异常。

## v2.1.0 (2026-12-30)

**新增 · 全自动语音**
- 窗口顶栏新增「🤖 全自动语音」开关，默认开启：Continuous SpeechRecognition 连续监听 + 实时 interim 逐词预览 + 停顿 1.3 秒自动断句提交 + AI 朗读结束自动续听。
- 朗读期间暂停收音并加 TTS 兜底超时，避免拾取外放声音或识别卡死；点击外教头像可打断朗读。
- 关闭开关或点击输入框即回退「按住说话」手动档，旧交互完全保留。

**改版 · 多邻国式卡通闯关界面**
- 绿色小猫头鹰品牌徽章、立体厚边按钮、XP / Lv. / 连胜进度条与升级提示、卡通贴纸与场景插画、彩色气泡与反馈徽章。
- 每轮开口 +10 XP，重构侧栏、顶部操作区、对话流、纠错抽屉与三个弹窗的层次与动效。

**文档与发布**
- 同步 `assets/chat-window/index.html`、`SKILL.md`、`README.md`，新增 `RELEASE_NOTES_v2.1.0.md`。
- 无头浏览器端到端验证：开局分支、自动识别停顿提交、猜意确认、XP 与开关切换均通过，无脚本异常。

## v2.0.0 (2026-12-30)

**新增 · 开局选项式分支**
- `branch-options` 生成 4 张开局分支卡（背景 + 你的角色 + AI 的角色 + 经典/伙伴模式），点选即建新分支并设为默认背景。
- `create-branch` / `list-branches` / `switch-branch` 管理 `parentId` 分支树；支持从任意轮次分叉与切回旧分支。
- `set-mode --mode classic|partner` 切换对话者语气与反馈详略。
- 具体背景支持 38 个内置场景自选与一句话自定义扩充。

**新增 · 发音随时纠正**
- `set-correction --on|--off` 切换即时纠音 / 异步复盘两档；默认即时。
- 评分芯片扩充为「发音 / 语法 / 地道改写 / 扩展词 / 猜意确认」；语音识别 interim 阶段实时逐词预览。
- 抽屉升级为四维（准确 / 流利 / 韵律 / 完整）、逐词删除线对照、日常地道与进阶双档改写、跟读句。
- 低置信不报分（少于 3 词），明确标注「规则化参考分，非声学实测」；给出 Azure / 腾讯智聆 / 讯飞 / OpenPronounce 可选声学引擎映射。

**修复**
- `create-branch` / `switch-branch` 曾输出两段 JSON 导致解析失败，已改为单一 JSON 输出。
- 中文提示开关曾清空对话历史，已修复。
- 捕获组纠错规则曾把 `$1` 原样显示，已改为动态代入用户原话。

**文档与资源**
- 新增 `references/branching-and-pronunciation.md`、`README.md`、`CHANGELOG.md`、`RELEASE_NOTES_v2.0.0.md`。
- 同步升级 `assets/chat-window/index.html`、SKILL.md、feedback-rubric.md。
- 吸收 GitHub 资源：`nishuzumi/gemini-teacher`、`OpenPronounce/OpenPronounce`、`YuanGongND/gopt`、`Anionex/treeAI`、`open-dict-data/ipa-dict`、`Kyubyong/g2p`、`nagidev/DialogueNodes`。

## v1.3.0 (2026-12-29)

- 加入「猜意确认」机制与 26 条中式直译高频错误规则。
- 形象窗口改为独立前端，含 4 位 AI 外教立绘与评分徽章。

## v1.0.0 (2026-12-29)

- 初始版本：38 个可自定义对话背景、5 类训练模式、每轮反馈卡、跟读复述与 7 轮间隔复习。

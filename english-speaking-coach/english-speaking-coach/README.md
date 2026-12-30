# 英语口语陪练 · English Speaking Coach v2.2.0

面向大学生的 AI 英语口语陪练 Skill + 仿 VocaAI 的清爽独立形象对话窗口。无需 API Key，解压即用。

## v2.2.0 新特性

1. **2D 建模卡通风景舞台**：顶部横幅换成 3 幅原创 2D 建模风卡通风景插画，按场景类别自动切换——旅途（小飞机 / 热气球 / 云海日出）、日常与校园（咖啡馆小镇 / 绿地长椅）、工作与考试（现代楼宇 / 小桥绿地）；头像两侧由场景主体构图，移除旧版粗糙椭圆与堆砌贴纸，头像徽章加白色描边更融入画面。
2. **🤖 全自动语音开关（默认开启）**：不用再按住麦克风——连续监听、实时逐词预览、停顿约 1.3 秒自动断句发送、AI 朗读结束后自动续听；朗读期间自动停听避免拾取自身语音，点外教头像可打断朗读；一键关闭即回到「按住说话」手动档。
3. **清爽对话界面**：去掉 XP / 等级 / 连胜等闯关游戏化元素、立体厚边按钮与卡通徽章，改用轻圆角与柔和阴影，保留彩色反馈徽章与猜意气泡，让界面只聚焦交流本身。
4. **开局选项式分支**：打开对话先给 4 张分支卡（情景 / 你的角色 / AI 的角色 / 经典·伙伴模式），点选一项即成为新分支的默认背景并由对话者开场；具体背景可从 38 个内置场景自选，或一句话自定义。
5. **对话分支树**：任意轮次可从当前节点分叉，旧分支完整保留并可随时切回；每条分支独立保存背景、模式与对话记录。
6. **发音随时纠正**：默认每轮即时给「发音 / 语法 / 地道改写 / 扩展词 / 猜意确认」反馈芯片；可一键切到异步复盘档，不打断对话。
7. **四维发音口径**：准确 Acc / 流利 Flu / 韵律 Pros / 完整 Comp，逐词删除线对照、日常地道与进阶双档改写、跟读句；无真实声学输入时明确标注「规则化参考分，非声学实测」，少于 3 词不报分。
8. **猜意确认**：说错时对话者先用 `I guess what you mean is: "<正确英文>" — did I get that right?` 确认真实意思再接话；26 条中式直译高频错误规则。

## 安装

将 `english-speaking-coach/`（或 release 附件 `english-speaking-coach.zip` 解压后的目录）放到：

- WorkBuddy 用户级技能目录：`~/.workbuddy/skills/english-speaking-coach/`
- 或项目级技能目录：`<workspace>/.workbuddy/skills/english-speaking-coach/`

保持 `SKILL.md` 位于技能根目录。然后在对话里说「开始英语练习」即可。

独立窗口：直接用 Chrome / Edge 打开 `assets/chat-window/index.html`（桌面可建快捷方式）。

## 文件结构

```text
english-speaking-coach/
├── SKILL.md                                 # 主协议（v2.2.0）
├── README.md / CHANGELOG.md / RELEASE_NOTES_v2.2.0.md
├── assets/
│   ├── backgrounds.json                     # 38 个内置对话背景（6 大类）
│   ├── session-review-template.md           # 复盘模板
│   └── chat-window/                         # 独立形象对话窗口（离线可用）
│       ├── index.html
│       └── assets/                          # 外教立绘、场景数据、图标
├── references/
│   ├── branching-and-pronunciation.md       # v2 开局分支 + 实时纠音协议与声学引擎映射
│   ├── feedback-rubric.md                   # 纠错优先级、反馈卡与四维评分口径
│   ├── methodology.md                       # GitHub 高星项目方法论依据
│   └── modes.md                             # 5 类训练模式与场景库
└── scripts/
    └── coach_data.py                        # 档案 / 分支树 / 会话 / 间隔复习（纯标准库）
```

## 学习数据

所有学习记录保存在 `~/.workbuddy/english-speaking-coach/`（与技能目录分离，升级不丢数据）：

- `profile.json` — 水平、目标、口音、默认背景
- `branches.json` — v2 分支树与随时纠音/模式设置
- `sessions.jsonl` — 会话与轮次日志
- `phrases.json` — 语境化语块与 7 轮间隔复习（6h → 18h → 1d → 2d → 3d → 7d → 14d）
- `reviews/` — 每场复盘

## 方法论来源

吸收自 GitHub 高星开源项目的训练结构与交互设计思路（未复制源码或专有内容）：

- `echo-loop/Echo-Loop`（5.3k★）精听跟读复述闭环
- `cuixueshe/earthworm`（11.4k★）整句主动输出与 FSRS
- `shimohq/chinese-programmer-wrong-pronunciation`（23.4k★）中文母语者误读归因
- `nishuzumi/gemini-teacher`（1.2k★）实时识别 + 即时反馈
- `OpenPronounce/OpenPronounce`（311★）四维评分与 `reliable` 低置信原则
- `YuanGongND/gopt`（235★，ICASSP 2022）多维多粒度发音评估框架
- `Anionex/treeAI`（50★）`parentId` 对话树分支
- 其余详见 `references/methodology.md` 与 `references/branching-and-pronunciation.md`

## 边界说明

- 浏览器离线窗口不接入声学评测引擎，展示的分数为确定性规则参考分，不是考试分数或音素实测。
- 真实音素级评分可选接入 Azure Pronunciation Assessment / 腾讯智聆 / 科大讯飞 / 自托管 OpenPronounce，字段映射见 `references/branching-and-pronunciation.md`。
- 不采集或上传语音数据；窗口进度保存在浏览器 localStorage，Skill 档案保存在本机。

## License

MIT（本 Skill 自有代码与文档；第三方参考项目版权归各自作者所有）。

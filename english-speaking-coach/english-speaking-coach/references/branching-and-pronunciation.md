# 开局分支与实时发音纠正 · v2.0.0 协议

本文件定义 v2.0.0 的两项核心升级，交互结构参考 VocaAI（选项式开局分支 + 逐轮评分芯片）与开源 Voca（异步复盘抽屉），分支树与发音口径参考本文末尾列出的 GitHub 项目。

## 一、开局选项式分支（Opening Branch Choice）

**原则**：由学习者开启对话时，通过选项决定对话者开展的**新分支**，并把该分支的「背景 + 角色 + 模式」设为本次默认背景；具体背景可自由自选或一句话自定义。AI 不替用户拍板开局背景，也不让用户从 38 个场景里盲选。

### 1. 开局选项卡（只出现一次）

调用 `coach_data.py branch-options` 得到 4 张分支卡，以中文简明列出，一次给全、不追问第二轮：

| 选项 | 背景（默认） | 你的角色 | AI 的角色 | 模式 |
|---|---|---|---|---|
| 1 | 飞机上和邻座闲聊 | 乘客 | 邻座旅客 | 经典模式 |
| 2 | 校园咖啡店点单 | 顾客 | 咖啡师 | 伙伴模式 |
| 3 | 团队站会汇报进度 | 实习生 | 团队成员 | 经典模式 |
| 4 | 早晨通勤闲聊 | 路人 | 对话搭档 | 伙伴模式 |

用户点选（回「1」/「飞机上」/任意编号）后，立即执行：

```bash
python <skill_dir>/scripts/coach_data.py create-branch --name "<分支名>" --background <id> --style classic|partner --set-default
python <skill_dir>/scripts/coach_data.py start-session --branch <branch_id>
```

并**立即用该背景的英文开场白开始对话**，不追加中文规则清单。若用户已有档案且上次复盘给出建议，可在选项卡上方用一行中文说明「延续上次：xxx」，但不代替选项。

### 2. 经典模式 vs 伙伴模式

| 模式 | 对话者语气 | 纠错方式 | 反馈卡详略 |
|---|---|---|---|
| `classic` 经典模式 | 贴近真实场景，不额外放慢、不额外解释 | 仅影响理解的关键错误触发猜意确认 | 最多 4 行，中文精简 |
| `partner` 伙伴模式 | 鼓励式，卡壳时自然给句子骨架 | 猜意确认附中文原因，主动给提示语块 | 可附中文解释与下一个可用chunk |

### 3. 具体背景自选与自定义

- 用户说「换背景 / 自选背景 / 我想练面试」：调用 `list-backgrounds` 给出匹配分类的候选（不超过 6 个），或按用户目标直接挑一个最贴合的；用户点定后 `create-branch` 开新分支，`set-background` 写入默认背景。
- 用户给一句话描述（如「深夜便利店和值夜班店员聊考研」）：`set-background --name "..." --setting "..."` 自动扩写角色、冲突点、目标语块与英文开场白，作为自定义背景落盘并开新分支，不反问细节。
- 对话中任意轮次说「开新分支 / 分叉 / 换个方向继续」：以当前分支为 `parent` 创建新分支，旧分支历史完整保留，可随时「切回分支 A」继续。

### 4. 分支树数据模型

`~/.workbuddy/english-speaking-coach/branches.json` 保存：

```json
{
  "active": "br_xxxxxx",
  "default": "br_xxxxxx",
  "items": [
    {"id":"br_xxxxxx","parent":"","name":"飞机上邻座 · 经典",
     "background":"on_plane_seatmate","style":"classic","created_at":"...","turns":0}
  ],
  "settings": {"live_correction": true, "mode": "classic"}
}
```

每条分支通过 `parent` 构成树，切换分支时 `switch-branch --id <id>` 同步恢复其默认背景与模式。会话事件 `start` 带 `branch`、`style`、`live_correction` 字段，便于复盘按分支统计。

## 二、发音随时纠正（Live Pronunciation Correction）

### 1. 触发时机与两种节奏

- **随时纠音开启**（默认，`set-correction --on`）：用户每说完一句，**当场**在用户气泡下挂出「发音 / 语法 / 地道改写 / 扩展词 / 猜意确认」评分芯片；若命中可推断错误，对话者先用一句英文 `I guess what you mean is: "<正确英文>" — did I get that right?` 确认意思，再自然接话。符合「说着说着就纠正」的体验。
- **随时纠音关闭**（`set-correction --off`）：对话流保持清爽，不插猜意气泡、不打断，纠错与评分全部异步收进复盘抽屉。符合开源 Voca「聊的时候不打断，聊完再看」的原则。用户说「别打断我 / 先只聊」时自动切到此档。
- **30 秒脱稿复述期间**：无论哪一档都暂停所有中途纠错，结束后只给整体反馈。

### 2. 四维发音口径（Acc / Flu / Pros / Comp）

参考 ICASSP 2022 GOPT 与 OpenPronounce 的多维评估结构，发音反馈分四层粒度与四个维度：

| 维度 | 观察内容 | 中文口径 |
|---|---|---|
| Accuracy 准确 | 音素/单词是否读准、是否漏词加词 | 准确 Acc |
| Fluency 流利 | 停顿密度、语速稳定性、犹豫词 | 流利 Flu |
| Prosody 韵律 | 词重音、意群切分、句尾语调 | 韵律 Pros |
| Completeness 完整 | 是否完整说出目标句、有无吞尾音 | 完整 Comp |

三层粒度：**音素/音节 → 单词 → 整句**。逐词对照用删除线标出原句问题词、绿色标出建议词；给「日常地道 / 进阶表达」双档改写与改写句跟读。

### 3. 诚实边界（重要）

- **无音频声学输入时**（打字模式、或没有接入语音评测引擎）：所有分数一律标注为「规则化参考分，非声学实测」，只依据文本长度、标点、错误规则做确定性估算；**绝不假装听得出精确音素、绝不编造 IPA 偏误**。
- **低置信不报分**：参考 OpenPronounce 的 `reliable` 标志，用户发言少于 3 个词或识别文本明显不完整时，不给具体分数，只给扩句骨架与跟读示范。
- **固定单一口音**：按档案 `accent`（US / UK）固定反馈口径，承认英美音变体，**清晰度优先于口音纯正**。

### 4. 可选真实声学评测接入（进阶）

若需要真正的音素级 IPA 评分，可在客户端/服务端接入以下任一声学引擎，映射本 Skill 的四维字段，不改动对话协议：

| 引擎 | 输出 | 说明 |
|---|---|---|
| Azure Pronunciation Assessment | Accuracy / Fluency / Prosody + phoneme 级 | 有每月免费额度层 |
| 腾讯智聆 SOE | 准确/流利/完整 + 音素偏误 | WebSocket 流式 |
| 科大讯飞流式语音评测 | 准确度/流利度/完整度 + 音节级 | 单次最长 5 分钟 |
| OpenPronounce（自托管） | overall/accuracy/fluency/prosodic + expected/heard phones | AGPL-3.0，本地 CPU 可跑，数据不出本机 |

接入后须保留 `reliable` 判定与「非考试分数」标注；用户语音与密钥默认只留本地。

## 三、GitHub 资源依据（v2.0.0 新增）

| 项目 | Stars | 吸收点 |
|---|---|---|
| `nishuzumi/gemini-teacher` | 1,213 | 实时语音识别 + 即时反馈 + 情景对话的触发时机 |
| `OpenPronounce/OpenPronounce` | 311 | 四维评分、expected vs heard 逐词对照、`reliable` 低置信不报分 |
| `YuanGongND/gopt` | 235 | ICASSP 2022 多维多粒度（音素/词/句）评估框架 |
| `Thiagohgl/ai-pronunciation-trainer` | 531 | 发音评分维度与「分数 + 一句具体建议」反馈格式 |
| `open-dict-data/ipa-dict` / `Kyubyong/g2p` | 834 / 940 | IPA 音标对照与拼写→音素映射思路 |
| `Anionex/treeAI` | 50 | `parentId` 对话树、从任意节点开分支并保留原路径 |
| `nagidev/DialogueNodes` | 545 | 分支节点结构（情景 / 角色 / 模式 三要素绑定） |
| `echo-loop/Echo-Loop` / `cuixueshe/earthworm` / `open-spaced-repetition/fsrs4anki` | 5,345 / 11,389 / 4,176 | 前版已吸收：精听跟读复述闭环、整句主动输出、间隔复习 |

仅吸收训练结构与交互设计思路，未复制任何项目源码或专有语料。

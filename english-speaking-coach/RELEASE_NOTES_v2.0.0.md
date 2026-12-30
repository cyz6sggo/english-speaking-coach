# Release v2.0.0 · 开局选项式分支 + 发音随时纠正

面向大学生的 AI 英语口语陪练 Skill，v2.0.0 按 VocaAI 的开局选项分支与实时发音纠正体验做了完整迭代，并融合多个 GitHub 高星发音评估与对话树项目的方法论。

## 核心更新

- **开局分支选项卡**：不再直接丢给用户一句英文，而是先给 4 张分支卡（情景、你的角色、AI 的角色、经典/伙伴模式），学习者点选一个即作为新分支的默认背景并由对话者开场；具体背景可从 38 个内置场景自选或一句话自定义。
- **对话分支树**：任意轮次可从当前节点开新分支，旧分支完整保留、随时切回；每条分支独立保存背景、模式与记录。
- **发音随时纠正（默认开）**：每轮发言后即时挂出「发音 / 语法 / 地道改写 / 扩展词 / 猜意确认」芯片；说错时对话者先用 `I guess what you mean is: "<正确英文>" — did I get that right?` 确认真实意思再接话。可一键切异步复盘档，不打断对话。
- **四维发音反馈**：准确 Acc / 流利 Flu / 韵律 Pros / 完整 Comp，逐词删除线对照、日常地道与进阶双档改写、跟读句；语音输入时实时逐词听写预览。
- **诚实边界**：无真实声学引擎输入时明确标注「规则化参考分，非声学实测」，少于 3 词不报分；可选接入 Azure / 腾讯智聆 / 讯飞 / 自托管 OpenPronounce 做真正音素级评测。

## 安装

下载 `english-speaking-coach.zip`，解压到 `~/.workbuddy/skills/`（保持 `english-speaking-coach/SKILL.md` 结构），然后说「开始英语练习」。独立形象窗口位于 `assets/chat-window/index.html`，Chrome / Edge 直接打开即可，无需 API Key。

## 校验

- `quick_validate.py`、`package_skill.py` 与 zip 完整性校验通过。
- 脚本端到端测试：分支选项、建分支、切分支、模式与随时纠音开关、会话记录全部通过。
- 前端 Playwright 端到端测试：开局 4 分支、猜意气泡、随时纠音开关、四维抽屉、38 背景自选、自定义背景、分支树分叉与切换全部通过，无页面报错。

## 参考项目

`nishuzumi/gemini-teacher` (1,213★)、`OpenPronounce/OpenPronounce` (311★)、`YuanGongND/gopt` (235★)、`Anionex/treeAI` (50★)、`echo-loop/Echo-Loop` (5,345★)、`cuixueshe/earthworm` (11,389★)、`shimohq/chinese-programmer-wrong-pronunciation` (23,378★) 等。仅吸收方法论与交互结构，未复制源码。

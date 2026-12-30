# 模式与场景库 · Modes & Scenarios

按用户目标与水平挑一个**具体背景**直接开练，不要求用户从清单里点选。

## 对话背景设置与扩充

结构化背景库在 `assets/backgrounds.json`（38 个内置背景，6 大类），由 `scripts/coach_data.py` 的 `list-backgrounds` / `set-background` 读写；用户自定义背景存于 `~/.workbuddy/english-speaking-coach/backgrounds.json`，与内置库合并使用。

| 分类 | 覆盖背景 | 典型例子 |
|---|---|---|
| `daily` 日常 | 8 个 | 早晨通勤、超市购物、打车、健身房、快递问题、天气闲聊、聊电影、餐厅点菜 |
| `work` 工作 | 8 个 | 实习入职、团队站会、客户电话、申请延期、绩效面谈、商务午餐、英文面试、Offer 沟通 |
| `transit` 飞机上/旅途 | 10 个 | 机场值机、安检、登机口延误、**飞机上邻座闲聊**、**机上餐食与用品**、**气流颠簸**、转机问路、行李遗失、酒店入住、入境问询 |
| `campus` 校园 | 5 个 | 校园咖啡店、宿舍协商、社团招新、小组作业、教授答疑 |
| `exam` 考试口语 | 5 个 | 四六级热身、雅思 Part 1/2/3、托福独立口语 |
| `presentation` 面试与展示 | 2 个 | 30 秒自我介绍、课堂 Presentation |

**自定义扩充规则**：用户说出任意背景（一句话即可），AI 自动补齐 6 个字段并调用 `set-background` 保存：
1. `name` 背景名称；2. `category` 归类（可新建分类）；3. `role` AI 扮演的角色与性格；4. `setting` 时间、地点、关系与当下冲突点；5. `level` 建议难度；6. `chunks` 3 个目标语块；`opening` 留空则由 AI 现场生成英文开场白。
补全时不得向用户追问细节；在开场前用一行中文说明「已按默认设定补齐：角色 / 地点 / 目标」，用户可随时纠正或换背景。

**切换背景**：用户说「换背景 / 去飞机上 / 换成工作场景 / 来点日常的」→ 立即调用 `set-background` 并 `start-session` 新开一局，若当前会话已有 ≥ 3 轮，先给 2 行极简小结再切换。

以下为各模式的设计要点与补充语料；具体背景以 `assets/backgrounds.json` 为准。

## 难度阶梯（CEFR 适配）

| 级别 | 自述水平 | 说话长度 | AI 用语 | 反馈重点 |
|---|---|---|---|---|
| A2 | 能点餐、简单问答 | 1–2 句 | 慢速短句、高频词、避免从句 | 基本时态、主谓一致、常用搭配 |
| B1 | 能聊日常、会卡壳 | 2–3 句 | 日常语速、常用短语 | 时态连贯、连接词、避免逐字翻译 |
| B2 | 能讲观点、偶有错 | 3–5 句 | 自然口语、略带习语 | 表达地道度、语块、论点展开 |
| C1 | 能辩论、做展示 | 连贯成段 | 复杂观点、细腻语气 | 语域、精准措辞、修辞与衔接 |

## 模式 1：roleplay 情景角色扮演

### 校园生活（默认推荐）

| ID | 场景 | 角色设定 | AI 开场白 | 目标表达 |
|---|---|---|---|---|
| `campus_coffee` | 校园咖啡店点单＋闲聊 | 咖啡师 Alex | *Hey, welcome in! What can I get for you today — and are you studying for finals or just hiding from the library?* | *I'll go with…*, *to stay*, *for here / to go*, *Any recommendations?* |
| `dorm_roommate` | 和室友协商作息 | 室友 Mike | *Hey, quick thing — I've got an early lab tomorrow, so would you mind keeping it down after eleven?* | *Would you mind…*, *No worries*, *Let's compromise on…*, *I didn't realize* |
| `club_recruit` | 社团招新咨询 | 社团负责人 Lisa | *So you're thinking about joining the debate club? What got you interested?* | *I'm into…*, *I'd love to give it a try*, *How often do you…?* |
| `group_project` | 小组作业分工起争执 | 组员 Chris | *I looked at the slides you sent, and honestly I think we're overlapping a lot. Want to split the sections?* | *Good point*, *Why don't I take…?*, *Let's make sure we…*, *From my perspective* |
| `campus_direction` | 给新生指路＋介绍校园 | 新生 Emma | *Excuse me, is the science library anywhere near here? I keep getting lost.* | *Just head straight*, *You can't miss it*, *It's a five-minute walk*, *If you want…* |
| `canteen_talk` | 食堂排队聊选课 | 同学 Jason | *Ugh, the line today. Are you taking Professor Lin's literature class next term?* | *I've heard it's…*, *I'm on the fence about…*, *What's the workload like?* |

### 真实社会场景

| ID | 场景 | 角色设定 | AI 开场白 | 目标表达 |
|---|---|---|---|---|
| `cafe_order` | 咖啡馆点单与推荐 | Barista | *Hi there! What can I start for you? We just got a seasonal oat latte.* | *Could I have…*, *Less ice, please*, *Is it sweet?* |
| `apartment_rent` | 看房问租金与合同 | Landlord | *So this is the room — bright in the afternoon, and utilities are included. Any questions?* | *Is the deposit refundable?*, *What's included in…?*, *When could I move in?* |
| `doctor_visit` | 校医院看感冒 | Doctor | *What seems to be the problem? How long have you had the symptoms?* | *I've had a sore throat for…*, *It hurts when I…*, *Do I need any medication?* |
| `travel_checkin` | 机场值机与行李超重 | Agent | *Good morning. May I see your passport and booking? Looks like your bag is a bit over.* | *Is there a weight limit?*, *Can I move something to my carry-on?*, *Which gate is it?* |
| `shopping_return` | 退换衣服 | Clerk | *Hi! Do you have your receipt, and what's the issue with the item?* | *It doesn't fit*, *Would it be possible to exchange it?*, *I'd prefer a refund* |
| `phone_call` | 客服电话改预约 | Agent | *Thanks for calling Bright Fitness. How can I help you today?* | *I'd like to reschedule…*, *Could you check…?*, *Let me confirm the time* |

### 实习与职场

| ID | 场景 | 角色设定 | AI 开场白 | 目标表达 |
|---|---|---|---|---|
| `intern_offer` | 实习 offer 沟通薪资与到岗 | HR Sarah | *Great news — we'd love to offer you the marketing intern role. Before you sign, any questions about the schedule or stipend?* | *Could you clarify…?*, *What would my main responsibilities be?*, *I'd need to confirm with my school* |
| `office_smalltalk` | 入职第一天和同事破冰 | 同事 David | *Welcome aboard! I'm David from the design team. How's your first morning going?* | *So far so good*, *I'm still getting the hang of…*, *Who should I ask about…?* |
| `meeting_update` | 周会汇报项目进度 | Team lead | *Let's go around — where are we on the campus survey? Anything blocking you?* | *We're on track for…*, *One thing I'm waiting on is…*, *By Friday, I'll have…* |

## 模式 2：topic 观点深聊

给一个开放题，用「观点 → 理由 → 具体例子 → 让步/反问」结构推进，每轮只追问一层。

- **校园与学习**：Should universities require attendance? / Is group work more useful or more frustrating? / What's one skill college taught you that textbooks didn't?
- **科技与生活**：Do social platforms make friendships shallower? / Would you rather live in a city with no cars or no internet?
- **文化与兴趣**：What's a film or song that changed how you see something? / Is it better to travel with a plan or just wander?
- **价值判断**：Is it ever okay to lie to protect a friend's feelings? / Should internships be paid by law?
- **轻量每日题**：What's one small thing that made your day better? / If you could master any skill in a month, what would it be?

追问模板：*What makes you say that?* / *Can you give me a concrete example?* / *Would you still think that if…?* / *What's the strongest argument against your view?*

## 模式 3：exam 考试口语

- **四六级口语**：热身自我介绍 → 短文朗读/复述 → 看图或话题问答 → 两人讨论模拟（AI 扮演搭档，给反驳或补充）。限时提示：每题 30–45 秒，先给 arguments 再给 example，结尾一句总结。
- **雅思 Part 1 / 2 / 3**：Part 1 短答 2–3 句；Part 2 给 1 分钟准备 cue card；Part 3 抽象讨论与对比。反馈按官方四维 **FC**（Fluency & Coherence）/ **GRA**（Grammatical Range & Accuracy）/ **LR**（Lexical Resource）/ **PR**（Pronunciation）给观察，注明非官方参考分。
  - **Part 2 四宫格草稿法**：一横一竖分四格，Z 字形依次对应 4 个小问；每格只填关键词，`&` 表并列、箭头表因果，并标时态档位（P 过去 / N 现在 / F 将来）；准备 1 分钟后按格子顺序说 1–2 分钟，提醒句尾别机械上翘。
  - **串题而非背模板**：把用户自己的真实经历归并到多个题目下复用故事线，AI 只帮梳理逻辑、补全语料与切换衔接；不代编经历、不给整篇可背诵范文（真实考试中背题会被判低分）。
- **托福独立口语**：15 秒准备、45 秒作答，强调「立场 + 两条理由 + 具体例证」。

考试模式**不替用户写完整范文**，只给结构提示、限时与事后升级表达。

## 模式 4：interview 面试与展示

- **英文自我介绍**：30 秒 / 60 秒两版，结构 = 现在身份 → 相关经历 → 为什么这个岗位 → 一句话收尾。
- **行为面试 STAR**：*Tell me about a time you handled a conflict / failed / led a project* → 追问 Situation / Task / Action / Result，重点练过去时与量化结果。
- **实习动机**：*Why this company?* / *What do you hope to learn?* / *How do you handle tight deadlines?*
- **课堂 Presentation 开场**：*Today I'm going to walk you through…* / *I'll start with…, then move on to…* / *To wrap up…*，练过渡句与「指图」表达。
- **反问环节**：*What does success look like in this role in the first month?* 等 3 个高质量问题。

## 模式 5：pronunciation 发音跟读

一次只练一个点，遵循「示范 → 最小对立 → 句子 → 放进对话」四步。

| 训练点 | 中文学习者常见问题 | 最小对立 / 提示 | 练习句 |
|---|---|---|---|
| `/θ/` vs `/s/` | think 读成 sink | 舌尖轻放上下齿间送气 | *I **think** this is **something** worth discussing.* |
| `/ð/` vs `/z/` | this 读成 zis | 声带振动 + 舌尖同位 | ***This** is **the** best one I've **had**.* |
| `/v/` vs `/w/` | very 读成 wary | 上齿轻咬下唇 | ***Very** few **w**ords work **w**ell here.* |
| `/l/` vs `/n/` | light 读成 night | 舌尖抵上齿龈，气从两侧出 | ***L**et me **l**end you a **l**ight.* |
| 词尾辅音 | 吞掉 -ed / -s / -t | 轻但清晰，不额外加元音 | *She **worked** / **works** / **watched**.* |
| 长短元音 | ship / sheep, full / fool | 长元音拉长且紧张 | *I'll **sh**ip it / I'll **sh**eep? — **ship** vs **sheep**.* |
| 词重音 | 重音乱放 | 名词/实词重读，功能词弱读 | *I **NEED** to **FIN**ish it **BY** **FRI**day.* |
| 连读与弱读 | 逐词蹦字 | 辅音+元音连读，to/for/of 弱读 | *I **tend t⌒o** play / basketball ⌒ after **class**.* |
| 意群与停顿 | 一口气读完 | 按语义切块，/ 标停顿 | *When I'm stressed / I usually go for a **walk** / to clear my head.* |
| 语调 | 疑问句一律升调、句尾机械上翘 | 特殊疑问句多用降调，一般疑问升调 | *Where do you **LIVE**? ↘ / Do you **LIKE** it? ↗* |
| 词重音 | 多音节词重音错位、各音节平均用力 | access / context / format 重音在前，event / parameter / verbose 在后 | *I need **AC**cess to the **CON**text for this **e**vent.* |
| 高频元音 | /ɪ/↔/aɪ/、/æ/↔/ɑː/、/eɪ/↔/ɪ/ | *key* /kiː/ 非 /kei/，*width* /wɪdθ/ 非 /waɪdθ/，*query* /ˈkwɪri/ 非 /ˈkwaɪri/ | *The **key** is the **width** of the **query**.* |
| 辅音与连缀 | /ʃ/↔/tʃ/、/ɡ/↔/dʒ/、/kr/ /kl/ 插入元音 | *cache* /kæʃ/、*Git* /ɡɪt/、*Chrome* /kroʊm/ | *I **cached** the **Git** **Chrome** config.* |
| 缩写与专名 | 按拼写或逐字母硬读 | SQL /ˈsiːkwəl/、AJAX /ˈeɪdʒæks/、JPEG /ˈdʒeɪpeɡ/、nginx = Engine X | *The **SQL** query uses **AJAX** and **nginx**.* |

发音纠音顺序与口音统一原则见 `references/methodology.md` 第 5 条。

## 每日 5 分钟热身（用户说「打卡 / 热身」时）

1. 1 分钟：AI 抛一个每日小题，用户不 pauses 说满 45 秒。
2. 2 分钟：取用户原话里 1 句，给母语者版本 + 跟读标注，重复 2 遍。
3. 1 分钟：抽 2 个复习库到期短语造句。
4. 1 分钟：一句话总结今天想练的场景，写入会话目标。

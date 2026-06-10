# AI Mock Interviewer 技术方案

## 1. 项目目标

本项目是一个基于个人材料的 AI 模拟面试工具。用户上传简历、科研材料、申请材料或项目说明后，系统自动解析材料，抽取候选人画像和经历块，并由 AI 面试官进行多轮动态提问。用户通过语音回答，系统自动完成语音识别、回答分析、状态更新、下一问生成、语音播报和最终报告生成。

当前聚焦两个主要场景：

- 求职面试：实习、校招、算法岗、工程岗、产品/运营等岗位面试。
- 升学面试：申研、申博、导师面谈、科研经历答辩等。

系统强调“端到端模拟”：上传材料后直接进入面试，问题由 AI 面试官语音输出，用户直接语音回答，中间不强制手动转文字。字幕、问题文字、开发者日志和历史记录均可按需打开。

## 2. 总体架构

系统采用前后端同源部署：

- 前端：原生 HTML/CSS/JavaScript，位于 `frontend/`。
- 后端：FastAPI，位于 `backend/`。
- 存储：本地文件存储，位于 `storage/`。
- 配置：`.env` 环境变量。
- 模型供应商：DeepSeek 负责文本理解、画像抽取、提问、评分、纠错和报告；MiniMax 负责面试官语音合成；本地 Whisper/faster-whisper 负责用户语音识别；PaddleOCR/Tesseract 可负责图片 OCR。

核心链路：

```text
上传材料
→ 文件类型检测
→ 文档解析 / OCR
→ 大模型抽取候选人画像
→ 创建面试会话和面试官初始状态
→ 策略控制器生成下一问策略
→ 大模型生成面试问题
→ MiniMax TTS 合成面试官语音
→ 用户录音回答
→ Whisper 语音识别
→ 大模型转写纠错
→ 大模型评分与反馈
→ 奖励/惩罚机制更新面试官状态
→ 继续生成下一问
→ 达到轮数后生成面试报告
```

## 3. 技术栈

### 3.1 后端

| 模块 | 技术 |
|---|---|
| Web 框架 | FastAPI |
| ASGI 服务 | Uvicorn |
| 数据校验 | Pydantic |
| PDF 解析 | pypdf |
| Word 解析 | python-docx |
| 图片处理 | Pillow |
| OCR | PaddleOCR / Tesseract，可关闭 |
| 语音识别 | faster-whisper / openai-whisper fallback |
| HTTP 调用 | Python 标准库 `urllib.request` |
| 会话存储 | 本地 JSON 文件 |
| 音频存储 | 本地 `storage/audio/` |
| 模型缓存 | 本地 `storage/models/whisper/` |

### 3.2 前端

| 模块 | 技术 |
|---|---|
| 页面结构 | 原生 HTML |
| 样式 | 原生 CSS |
| 交互 | 原生 JavaScript |
| 录音 | Browser MediaRecorder API |
| 音量条 | Web Audio API / AudioContext / AnalyserNode |
| 音频播放 | HTMLAudioElement |
| 拖拽上传 | Drag and Drop API |

### 3.3 模型与供应商

| 能力 | 当前方案 |
|---|---|
| 文本大模型 | DeepSeek，默认 `deepseek-chat` 或 `.env` 指定模型 |
| 语音合成 | MiniMax TTS，默认 `speech-2.8-turbo` |
| 语音识别 | 本地 faster-whisper，默认 `base` 模型 |
| OCR | PaddleOCR 或 Tesseract，可配置关闭 |
| 英文面试 | 前端语言模式 + 后端 session.language + ASR/TTS/LLM 语言约束 |

## 4. 目录结构

```text
backend/
  main.py                       FastAPI 入口和 API 编排
  config.py                     .env 配置读取
  models/
    interview.py                面试状态和结果数据模型
    material.py                 材料解析结果数据模型
  services/
    file_detector.py            文件类型检测
    document_parser.py          PDF/Word/TXT 文本解析
    ocr_service.py              图片 OCR
    llm_client.py               DeepSeek/MiniMax 文本模型客户端
    profile_service.py          候选人画像抽取
    question_service.py         问题生成与 fallback
    answer_service.py           回答评分与样板回答
    reward_service.py           奖励/惩罚机制
    strategy_service.py         面试策略控制器
    speech_service.py           用户语音识别
    tts_service.py              面试官语音合成
    report_service.py           面试报告生成
    state_manager.py            状态边界和状态更新
    session_store.py            会话记录存储
    material_cache.py           材料解析缓存

frontend/
  index.html                    页面结构
  styles.css                    科技风 UI、动画、状态颜色
  app.js                        交互逻辑、录音、上传、状态渲染

storage/
  uploads/                      上传材料
  audio/                        用户录音和 TTS 音频
  records/                      面试记录
  material_cache/               解析后的材料缓存
  models/whisper/               本地语音识别模型缓存

scripts/
  manual_test_*.py              各模块手动测试脚本
```

## 5. 配置方案

所有敏感配置放在 `.env`，仓库提供 `.env.example`。

关键配置：

```env
LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

TTS_PROVIDER=minimax
MINIMAX_API_KEY=
MINIMAX_BASE_URL=https://api.minimaxi.com/v1
MINIMAX_TTS_MODEL=speech-2.8-turbo
MINIMAX_VOICE_ID=

OCR_PROVIDER=disabled
OCR_LANGUAGE=ch

SPEECH_PROVIDER=local_whisper
SPEECH_MODEL=base
SPEECH_MODEL_DIR=storage/models/whisper
SPEECH_LANGUAGE=zh
SPEECH_DEVICE=cpu
SPEECH_COMPUTE_TYPE=int8
SPEECH_VAD_FILTER=true
SPEECH_BEAM_SIZE=5
SPEECH_LLM_CORRECTION=true

MIN_INTERVIEW_QUESTIONS=8
MAX_INTERVIEW_QUESTIONS=15
MAX_UPLOAD_MB=50
```

说明：

- DeepSeek key 用于所有文本大模型能力。
- MiniMax key 和 voice id 用于面试官语音合成。
- faster-whisper 首次运行会下载模型，之后从本地缓存读取。
- PaddleOCR 首次运行也可能下载 OCR 模型。
- 英文模式不依赖 `.env` 改 `SPEECH_LANGUAGE`，系统会按会话语言临时传入 `en`。

## 6. 材料解析模块

### 6.1 文件类型检测

`backend/services/file_detector.py` 根据后缀识别：

- `.pdf`
- `.docx`
- `.png/.jpg/.jpeg`
- `.txt`

前端限制同样支持这些格式。

### 6.2 文档解析

`backend/services/document_parser.py` 负责：

- PDF 文本提取
- Word 段落和表格文本提取
- TXT 文本读取
- 图片型 PDF 或图片简历提示走 OCR

### 6.3 OCR

`backend/services/ocr_service.py` 支持：

- `OCR_PROVIDER=disabled`
- `OCR_PROVIDER=tesseract`
- `OCR_PROVIDER=paddleocr`

PaddleOCR 中文效果更好，但安装和首次模型下载更重。当前系统允许先关闭 OCR，优先跑通完整面试链路。

## 7. 候选人画像抽取

`ProfileService` 调用 `LLMClient.extract_profile()`，将原始材料抽取为通用申请者画像。

核心设计原则：

- 不强绑定“求职简历”字段。
- 求职项目经历、科研经历、课程项目、实习、论文、竞赛统一整理为 `experience_blocks`。
- 保留 `skills`、`publications`、`awards`、`motivation_clues`、`strengths`、`risk_points`、`interview_focus` 等字段。
- 支持 `scenario=job/academic/unknown`。

示例结构：

```json
{
  "scenario": "academic",
  "identity": {},
  "target": {},
  "education": [],
  "skills": [],
  "experience_blocks": [],
  "publications": [],
  "awards": [],
  "motivation_clues": [],
  "strengths": [],
  "risk_points": [],
  "interview_focus": []
}
```

## 8. 面试会话模型

`InterviewState` 定义在 `backend/models/interview.py`。

核心状态：

| 指标 | 默认值 | 含义 | 高分是否利好 |
|---|---:|---|---|
| `mood` 情绪 | 60 | 面试官对回答的即时认可和耐心 | 是 |
| `pressure` 压力 | 35 | 面试压迫感和追问强度 | 否 |
| `skepticism` 怀疑 | 40 | 对真实性、含金量和贡献边界的怀疑 | 否 |
| `interest` 兴趣 | 70 | 对某段经历继续深挖的兴趣 | 是 |
| `strictness` 严格 | 55 | 对指标、证据、baseline、边界的要求 | 否 |
| `depth_preference` 深挖偏好 | 65 | 偏向技术/科研纵深问题的程度 | 中性偏利好 |

其他状态：

- `question_count`
- `min_questions`
- `max_questions`
- `stage`
- `covered_topics`
- `uncovered_focus`
- `mode`
- `persona`

### 8.1 状态边界

`state_manager.py` 对状态进行裁剪，防止模型输出过激变化。

| 指标 | 取值范围 | 单轮最大变化 |
|---|---:|---:|
| mood | 25-90 | ±6 |
| pressure | 10-75 | ±6 |
| skepticism | 10-75 | ±6 |
| interest | 20-95 | ±6 |
| strictness | 20-80 | ±5 |
| depth_preference | 20-90 | ±5 |

## 9. 面试模式与人格

### 9.1 训练模式

| 模式 | 值 | 特点 |
|---|---|---|
| 压力面 | `pressure` | 高压快节奏，关注漏洞、反例、失败、贡献边界 |
| 技术/科研深挖 | `deep_dive` | 追问方法、实现、实验、消融、局限 |
| 友好引导 | `friendly` | 先帮助候选人讲清主线，再逐渐加难 |
| 综合随机 | `mixed` | 技术、压力、动机、行为题混合 |

模式会影响初始状态：

| 模式 | mood | pressure | skepticism | strictness | interest | depth_preference |
|---|---:|---:|---:|---:|---:|---:|
| pressure | 50 | 58 | 56 | 66 | 62 | 默认 |
| deep_dive | 58 | 42 | 46 | 68 | 76 | 82 |
| friendly | 76 | 24 | 30 | 44 | 78 | 默认 |
| mixed | 默认 | 默认 | 默认 | 默认 | 默认 | 默认 |

### 9.2 面试官人格

| 人格 | 值 | 影响 |
|---|---|---|
| 大厂技术面 | `tech_lead` | 关注工程落地、复杂度、性能、可维护性和真实贡献 |
| 冷面导师 | `cold_mentor` | 严格和怀疑更高，情绪更冷 |
| 压力 HR | `pressure_hr` | 压力和怀疑更高，关注动机、稳定性、边界感 |
| 友好学长/学姐 | `friendly_senior` | 情绪和兴趣更高，压力更低 |

人格叠加规则：

```text
cold_mentor:
  strictness +8
  skepticism +6
  mood -8

pressure_hr:
  pressure +10
  skepticism +4

friendly_senior:
  mood +10
  interest +6
  pressure -8
```

## 10. 提问策略控制器

核心文件：`backend/services/strategy_service.py`。

早期系统只把状态分数传给大模型，模型知道“压力高、怀疑高、兴趣高”，但不知道具体该如何改变下一问。现在增加了策略控制器：

```text
当前状态
+ 最近奖励事件
+ 最近问题类型
+ 场景
+ 模式
+ 人格
→ interview_strategy
→ 交给大模型生成下一问
```

`interview_strategy` 包含：

```json
{
  "state_interpretation": {},
  "recent_question_types": [],
  "recent_reward_events": [],
  "target_question_type": "evidence_challenge",
  "target_question_label": "证据挑战",
  "strategy_reason": "上一轮回答空泛，下一问必须追证据和个人贡献",
  "tone": "冷静、简短、学术审稿式",
  "must_ask": ["数字或样例", "谁做了什么", "如何证明不是包装"],
  "preferred_answer": "直接回应质疑，用事实、数字、边界和复盘支撑，不绕开问题。",
  "avoid": ["重复上一题", "泛泛要求介绍项目"],
  "difficulty_guidance": "难度不一定升高，但必须更具体、更封闭，逼出证据。",
  "state_rules": {}
}
```

### 10.1 题型集合

| 题型 | 含义 |
|---|---|
| `opening` | 开场校准 |
| `experience` | 经历贡献 |
| `technical` | 技术细节 |
| `research` | 科研深挖 |
| `motivation` | 动机匹配 |
| `pressure` | 压力质疑 |
| `scenario` | 情景迁移 |
| `reflection` | 复盘反思 |
| `closing` | 收尾确认 |
| `evidence_challenge` | 证据挑战 |
| `validation_deep_dive` | 可信度深挖 |

### 10.2 状态到题型的映射

主要规则：

- 第一问固定为 `opening`。
- 上一轮触发 `vague_warning`，下一题优先 `evidence_challenge`。
- 上一轮触发 `evidence_crit`，下一题优先 `validation_deep_dive`。
- 上一轮触发 `logic_combo`，下一题倾向 `scenario`。
- 上一轮触发 `pressure_break`，下一题倾向 `reflection`。
- `skepticism >= 66`，优先压力质疑。
- `strictness >= 70`，优先技术/科研细节。
- `mode=pressure` 或 `pressure >= 64`，保持压力追问。
- `mode=deep_dive` 或 `depth_preference >= 78`，进入技术/科研深挖。
- `interest >= 78`，深挖当前亮点。
- 避免连续两轮同类问题。

## 11. 问题生成

核心文件：`backend/services/question_service.py` 和 `backend/services/llm_client.py`。

问题生成输入：

- 候选人画像 `profile`
- 当前会话 `session`
- 历史问答 `history`
- 面试官状态 `state`
- 面试策略 `interview_strategy`
- 场景 `scenario`
- 模式 `mode`
- 人格 `persona`
- 语言 `language`

模型输出格式：

```json
{
  "question": "",
  "question_type": "",
  "difficulty": 3,
  "expected_points": [],
  "reason": "",
  "state_delta": {}
}
```

要求：

- 问题像真人一句话问出，不写成清单。
- `question_type` 尽量等于 `interview_strategy.target_question_type`。
- `state_delta` 每项控制在 -4 到 4。
- 英文模式下问题、expected_points、reason 全部使用英文。

如果大模型失败，系统使用本地 fallback：

- 中文 fallback：`build_dev_question`
- 英文 fallback：`build_dev_question_en`

## 12. 回答分析与样板回答

核心文件：`backend/services/answer_service.py`。

回答分析输出：

```json
{
  "clarity": 0,
  "depth": 0,
  "relevance": 0,
  "evidence": 0,
  "confidence": 0,
  "problems": [],
  "good_points": [],
  "suggested_improvement": "",
  "sample_answer": "",
  "should_follow_up": true,
  "state_delta": {}
}
```

评分字段：

| 字段 | 含义 |
|---|---|
| clarity | 表达清晰度 |
| depth | 技术/科研深度 |
| relevance | 是否回答当前问题 |
| evidence | 证据、指标、案例支撑 |
| confidence | 回答确定性和稳定度 |

字幕中展示：

- 用户转写文本
- 评分项
- 本轮建议
- 样板回答 `sample_answer`

英文模式下，问题、建议、优点、问题、样板回答均要求英文输出。

## 13. 奖励与惩罚机制

核心文件：`backend/services/reward_service.py`。

奖励系统不是单纯展示动画，而是会产生 `state_delta`，反过来影响下一题策略。

| 事件 | 触发条件 | 状态变化 | 下一题倾向 |
|---|---|---|---|
| `evidence_crit` 证据暴击 | evidence >= 7 | interest +4, skepticism -5, pressure -2 | 可信度深挖、baseline、复现 |
| `logic_combo` 逻辑连击 | clarity/depth/relevance >= 7 | mood +3, interest +4, skepticism -3 | 迁移题、反事实题 |
| `pressure_break` 抗压成功 | pressure >= 58 且平均分 >= 6 | mood +4, pressure -5, interest +2 | 复盘和稳定性 |
| `recovery` 补救加分 | 上轮 <5，本轮 >=6 | mood +5, interest +3, skepticism -4 | 继续展开优势 |
| `research_flavor` 科研味上来了 | academic 且 depth >=7/evidence >=6 | interest +5, strictness -2 | 科研方法和实验 |
| `deep_dive_bonus` 深挖有效 | deep_dive 且 depth >=7 | interest +3, depth_preference +2 | 技术/科研纵深 |
| `vague_warning` 空泛警告 | 平均分 <4.8 或 evidence 低且有问题 | pressure +4, skepticism +4, strictness +2, mood -2 | 证据挑战 |
| `encouragement` 友好鼓励 | friendly 且平均分 >=5 | mood +3, interest +2, pressure -2 | 引导式追问 |
| `steady` 稳定发挥 | 无其他奖励且平均分 >=6 | mood +2, interest +1 | 正常推进 |

前端奖励卡片会显示 40 秒。

## 14. 语音识别链路

核心文件：`backend/services/speech_service.py`。

当前优先使用本地 faster-whisper：

```text
浏览器 MediaRecorder
→ webm/mp4 音频
→ FastAPI 保存到 storage/audio/
→ faster-whisper 转写
→ 中文模式做简繁转换和专业词纠错
→ 可选 DeepSeek 纠错层
→ 提交给回答分析
```

关键优化：

- `KMP_DUPLICATE_LIB_OK=TRUE` 规避部分 Windows OpenMP 冲突。
- `HF_HUB_DISABLE_XET=1` 减少 HuggingFace 下载问题。
- VAD 过滤为空时会自动用 `vad_filter=False` 重试。
- 音频过小会返回警告，用前端音量条辅助判断是否真的录到麦克风。
- 英文模式下 ASR 传入 `language=en`，并跳过中文词典替换。

## 15. 语音合成链路

核心文件：`backend/services/tts_service.py`。

MiniMax TTS 请求：

- 模型：`.env` 中的 `MINIMAX_TTS_MODEL`，默认 `speech-2.8-turbo`
- 音色：`.env` 中的 `MINIMAX_VOICE_ID`
- 输出：mp3，保存到 `storage/audio/`

语言：

- 中文模式：`language_boost=Chinese`
- 英文模式：`language_boost=English`

语音风格由状态控制：

| 状态 | 语音风格 |
|---|---|
| pressure/strictness 很高 | 更快、更强、更低音，emotion=angry |
| skepticism 高 | 稍慢、低音，emotion=neutral |
| interest/mood 高 | 稍快、略高音，emotion=happy |
| mood 低 | 稍慢、低音，emotion=neutral |

## 16. 前端交互与 UI 设计

核心文件：`frontend/index.html`、`frontend/styles.css`、`frontend/app.js`。

主要界面：

- 上传视图：拖拽材料、选择场景、目标、材料缓存、模式、人格。
- 面试主界面：面试官头像、状态指标、吐槽气泡、问题卡片、录音按钮、音量条。
- 字幕面板：默认隐藏，可显示问题、回答、评分、建议、样板回答。
- 设置面板：轮数区间、自动播放、字幕默认显示、问题文字显示。
- 记录面板：历史会话和清除记录。
- 开发者面板：请求记录、快照、清空日志。

### 16.1 录音交互

- 点击录音按钮或按 `R` 开始录音。
- 再次点击或按 `R` 停止录音。
- 停止后自动提交。
- 音量条实时显示麦克风输入。
- 如果录音文件过小，前端会提示可能没有录到麦克风。

### 16.2 状态可视化

颜色语义：

- 绿色：对候选人有利。
- 橙色：中间/需要注意。
- 红色：对候选人不利。

因此：

- mood/interest 高为绿色。
- pressure/skepticism/strictness 高为红色。
- pressure/skepticism/strictness 下降是正向变化。
- mood/interest 下降是负向变化。

分数变化和奖励卡片停留 40 秒，便于用户观察。

### 16.3 英文模式

右上角 `EN` 按钮控制英文面试模式。

英文模式影响：

- 前端主要显示文案。
- 启动面试时传入 `language=en`。
- 问题生成使用英文。
- 用户语音识别按英文识别。
- 回答分析、建议、样板回答使用英文。
- TTS 使用 MiniMax English language boost。
- 报告使用英文。

## 17. API 设计

主要接口：

| 接口 | 方法 | 用途 |
|---|---|---|
| `/` | GET | 返回前端页面 |
| `/api/health` | GET | 健康检查 |
| `/api/material/upload` | POST | 表单上传材料 |
| `/api/material/upload-bytes` | POST | 字节上传材料 |
| `/api/material/cache` | GET/DELETE | 查看/清空材料缓存 |
| `/api/material/cache/{material_id}` | GET/DELETE | 读取/删除单个材料缓存 |
| `/api/interview/start` | POST | 创建面试会话 |
| `/api/interview/{session_id}/answer` | POST | 文本回答提交 |
| `/api/interview/{session_id}/voice-answer-bytes` | POST | 语音回答提交 |
| `/api/interview/{session_id}/finish` | POST | 结束并生成报告 |
| `/api/interview/{session_id}/tts` | POST | 单独合成 TTS |
| `/api/records` | GET/DELETE | 查看/清空历史记录 |
| `/api/records/{session_id}` | GET/DELETE | 查看/删除单个会话 |

## 18. 存储设计

当前使用本地文件存储，便于快速开发和一键运行。

| 目录 | 内容 |
|---|---|
| `storage/uploads/` | 上传的原始材料 |
| `storage/audio/` | 用户录音和面试官 TTS |
| `storage/records/` | 面试会话 JSON |
| `storage/material_cache/` | 解析后的材料缓存 |
| `storage/models/whisper/` | Whisper 模型缓存 |

材料缓存用于同一份简历反复测试时避免重复解析。

## 19. 测试方案

模块测试脚本位于 `scripts/`。

常用命令：

```powershell
python scripts/manual_test_config.py
python scripts/manual_test_deepseek.py
python scripts/manual_test_minimax.py
python scripts/manual_test_file_detect.py .\sample.pdf
python scripts/manual_test_document_parse.py .\sample.docx
python scripts/manual_test_ocr.py .\sample.png
python scripts/manual_test_profile_extract.py
python scripts/manual_test_question_generation.py
python scripts/manual_test_answer_analysis.py
python scripts/manual_test_interview_loop.py
python scripts/manual_test_report.py
python scripts/manual_test_speech.py .\storage\audio\answer.m4a
python scripts/manual_test_tts.py
python scripts/manual_test_full_chain.py --audio .\storage\audio\answer.m4a --tts
```

运行服务：

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

浏览器访问：

```text
http://127.0.0.1:8000/
```

## 20. 当前限制

- 前端仍是原生 JS，复杂状态越来越多，后期可以迁移到 React/Vue。
- 本地 Whisper 的英文/中文识别效果取决于模型大小，`base` 速度快但准确率有限。
- MiniMax TTS 情绪能力依赖音色和模型支持，当前通过 speed/vol/pitch/emotion 做粗粒度控制。
- OCR 对复杂版式简历仍可能不稳定。
- 当前本地存储不适合多用户生产环境。
- 策略控制器已能影响提问方向，但还可以进一步引入更细的题库权重和长期学习记录。

## 21. 后续优化方向

1. 引入数据库：SQLite/PostgreSQL，替代本地 JSON。
2. 前端框架化：迁移到 React 或 Vue，拆分组件和状态管理。
3. 增加多供应商语音识别：阿里云、腾讯云、讯飞、百度等。
4. 加入大模型视觉识别：对图片型 PDF/扫描简历更友好。
5. 更强的题型调度：题型覆盖率、重复惩罚、难度曲线、知识点图谱。
6. 面试官人格库：不同导师、HR、技术负责人风格模板。
7. 报告可导出：Markdown、PDF、Word。
8. 长期训练档案：记录用户多次面试表现，生成能力成长曲线。
9. 更自然的语音交互：端点检测、自动停顿判断、打断和追问。
10. 部署方案：Docker、一键启动脚本、云服务器部署。

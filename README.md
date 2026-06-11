# AI Mock Interviewer 技术方案

AI Mock Interviewer 是一个基于个人材料的 AI 模拟面试系统。用户上传简历、科研材料、申请材料或项目说明后，系统自动解析内容，抽取候选人画像和经历块，并由 AI 面试官进行多轮动态提问。用户通过语音回答，系统自动完成语音识别、回答分析、状态更新、下一问生成、语音播报和最终报告生成。

完整技术方案见：[docs/technical_solution.md](docs/technical_solution.md)

## 1. 项目目标

当前系统聚焦两个场景：

- 求职面试：实习、校招、算法岗、工程岗、产品/运营等岗位面试。
- 升学面试：申研、申博、导师面谈、科研经历答辩等。

系统目标是实现端到端模拟面试：

```text
上传材料
→ 自动解析材料
→ 抽取候选人画像
→ AI 面试官语音提问
→ 用户语音回答
→ 自动语音识别
→ 回答评分与反馈
→ 面试官状态变化
→ 动态生成下一问
→ 生成最终报告
```

## 2. 总体架构

系统采用前后端同源部署：

| 层级 | 技术 |
|---|---|
| 前端 | 原生 HTML / CSS / JavaScript |
| 后端 | FastAPI |
| 服务运行 | Uvicorn |
| 数据校验 | Pydantic |
| 文档解析 | pypdf / python-docx |
| OCR | PaddleOCR / Tesseract，可关闭 |
| 语音识别 | faster-whisper / openai-whisper fallback |
| 文本大模型 | DeepSeek |
| 语音合成 | MiniMax TTS |
| 存储 | 本地 JSON + 文件目录 |

核心链路：

```text
Material Upload
→ File Detection
→ Document Parse / OCR
→ Profile Extraction
→ Interview Session
→ Strategy Controller
→ Question Generation
→ TTS
→ User Recording
→ Speech Recognition
→ Transcript Correction
→ Answer Analysis
→ Reward / Penalty
→ State Update
→ Next Question
→ Final Report
```

## 3. 核心模块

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
  app.js                        上传、录音、语言切换、状态渲染
```

## 4. 面试官状态指标

系统为 AI 面试官维护一组状态指标，用于影响语气、题型、追问强度和奖励反馈。

| 指标 | 默认值 | 含义 | 高分是否利好 |
|---|---:|---|---|
| `mood` 情绪 | 60 | 面试官对回答的即时认可和耐心 | 是 |
| `pressure` 压力 | 35 | 面试压迫感和追问强度 | 否 |
| `skepticism` 怀疑 | 40 | 对真实性、含金量和贡献边界的怀疑 | 否 |
| `interest` 兴趣 | 70 | 对某段经历继续深挖的兴趣 | 是 |
| `strictness` 严格 | 55 | 对指标、证据、baseline、边界的要求 | 否 |
| `depth_preference` 深挖偏好 | 65 | 偏向技术/科研纵深问题的程度 | 中性偏利好 |

状态边界：

| 指标 | 取值范围 | 单轮最大变化 |
|---|---:|---:|
| mood | 25-90 | ±6 |
| pressure | 10-75 | ±6 |
| skepticism | 10-75 | ±6 |
| interest | 20-95 | ±6 |
| strictness | 20-80 | ±5 |
| depth_preference | 20-90 | ±5 |

## 5. 面试模式与人格

### 训练模式

| 模式 | 值 | 特点 |
|---|---|---|
| 压力面 | `pressure` | 高压快节奏，关注漏洞、反例、失败、贡献边界 |
| 技术/科研深挖 | `deep_dive` | 追问方法、实现、实验、消融、局限 |
| 友好引导 | `friendly` | 先帮助候选人讲清主线，再逐渐加难 |
| 综合随机 | `mixed` | 技术、压力、动机、行为题混合 |

### 面试官人格

| 人格 | 值 | 影响 |
|---|---|---|
| 大厂技术面 | `tech_lead` | 关注工程落地、复杂度、性能、可维护性和真实贡献 |
| 冷面导师 | `cold_mentor` | 严格和怀疑更高，情绪更冷 |
| 压力 HR | `pressure_hr` | 压力和怀疑更高，关注动机、稳定性、边界感 |
| 友好学长/学姐 | `friendly_senior` | 情绪和兴趣更高，压力更低 |

## 6. 提问策略控制器

系统使用 `strategy_service.py` 作为提问策略控制器。

策略输入：

```text
当前状态
+ 最近奖励事件
+ 最近问题类型
+ 场景
+ 模式
+ 人格
```

策略输出：

```json
{
  "target_question_type": "evidence_challenge",
  "tone": "冷静、简短、学术审稿式",
  "must_ask": ["数字或样例", "谁做了什么", "如何证明不是包装"],
  "preferred_answer": "直接回应质疑，用事实、数字、边界和复盘支撑。",
  "avoid": ["重复上一题", "泛泛要求介绍项目"],
  "difficulty_guidance": "更具体、更封闭，逼出证据。"
}
```

题型集合：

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
| `evidence_challenge` | 证据挑战 |
| `validation_deep_dive` | 可信度深挖 |

## 7. 奖励与惩罚机制

奖励系统不仅用于 UI 展示，也会反向影响下一轮问题。

| 事件 | 触发条件 | 状态变化 | 下一题倾向 |
|---|---|---|---|
| `evidence_crit` 证据暴击 | evidence >= 7 | interest +4, skepticism -5, pressure -2 | 可信度深挖、baseline、复现 |
| `logic_combo` 逻辑连击 | clarity/depth/relevance >= 7 | mood +3, interest +4, skepticism -3 | 迁移题、反事实题 |
| `pressure_break` 抗压成功 | pressure >= 58 且平均分 >= 6 | mood +4, pressure -5, interest +2 | 复盘和稳定性 |
| `recovery` 补救加分 | 上轮 <5，本轮 >=6 | mood +5, interest +3, skepticism -4 | 继续展开优势 |
| `research_flavor` 科研味上来了 | academic 且 depth/evidence 较高 | interest +5, strictness -2 | 科研方法和实验 |
| `deep_dive_bonus` 深挖有效 | deep_dive 且 depth >=7 | interest +3, depth_preference +2 | 技术/科研纵深 |
| `vague_warning` 空泛警告 | 平均分低或 evidence 低 | pressure +4, skepticism +4, strictness +2, mood -2 | 证据挑战 |
| `encouragement` 友好鼓励 | friendly 且表现尚可 | mood +3, interest +2, pressure -2 | 引导式追问 |
| `steady` 稳定发挥 | 无其他奖励且平均分 >=6 | mood +2, interest +1 | 正常推进 |

## 8. 语音链路

### 用户语音识别

```text
Browser MediaRecorder
→ webm/mp4 音频
→ FastAPI 保存到 storage/audio/
→ faster-whisper 转写
→ 中文模式做简繁转换和专业词纠错
→ 可选 DeepSeek 纠错
→ 回答分析
```

英文模式下：

- ASR 传入 `language=en`
- 跳过中文词典替换
- DeepSeek 纠错按英文面试语境处理

### 面试官语音合成

MiniMax TTS 根据面试官状态控制语音风格：

| 状态 | 语音风格 |
|---|---|
| pressure/strictness 很高 | 更快、更强、更低音 |
| skepticism 高 | 稍慢、低音 |
| interest/mood 高 | 稍快、略高音 |
| mood 低 | 稍慢、低音 |

英文模式下使用：

```json
{
  "language_boost": "English"
}
```

## 9. 前端交互

前端支持：

- 拖拽上传材料。
- 使用已解析材料缓存。
- 手动选择面试场景、目标、面试模式、面试官人格。
- 一键切换中文/英文面试。
- 面试官问题自动语音播报。
- 按 `R` 开始/停止录音。
- 录音音量条。
- 字幕默认隐藏，可显示问题、回答、评分、建议、样板回答。
- 面试官头像、气泡和状态指标动态变化。
- 奖励/惩罚卡片停留 40 秒。
- 历史记录和开发者日志。
- 结束后生成总体评分和分析报告。

状态颜色语义：

- 绿色：对候选人有利。
- 橙色：中间/需要注意。
- 红色：对候选人不利。

## 10. API 概览

| 接口 | 方法 | 用途 |
|---|---|---|
| `/` | GET | 返回前端页面 |
| `/api/health` | GET | 健康检查 |
| `/api/material/upload` | POST | 表单上传材料 |
| `/api/material/upload-bytes` | POST | 字节上传材料 |
| `/api/material/cache` | GET/DELETE | 查看/清空材料缓存 |
| `/api/interview/start` | POST | 创建面试会话 |
| `/api/interview/{session_id}/answer` | POST | 文本回答提交 |
| `/api/interview/{session_id}/voice-answer-bytes` | POST | 语音回答提交 |
| `/api/interview/{session_id}/finish` | POST | 结束并生成报告 |
| `/api/records` | GET/DELETE | 查看/清空历史记录 |

## 11. 本地运行

安装依赖：

```powershell
python -m pip install -r requirements.txt
```

复制配置：

```powershell
Copy-Item .env.example .env
```

默认只需要在 `.env` 里填写两个私密字段：

```env
DEEPSEEK_API_KEY=你的 DeepSeek Key
MINIMAX_API_KEY=你的 MiniMax Key
```

首次运行语音识别和图片 OCR 时，`faster-whisper` / `paddleocr` 可能会自动下载模型文件，下载位置由 `.env` 中的 `SPEECH_MODEL_DIR=storage/models/whisper` 等配置控制。

启动服务：

```powershell
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Windows 也可以直接双击项目根目录的 `start_interviewer.bat`，脚本会使用 `pytorch` conda 环境启动服务并自动打开浏览器。

打开页面：

```text
http://127.0.0.1:8000/
```

## 12. 文档

- [完整技术方案](docs/technical_solution.md)
- [需求分析](docs/requirements.md)
- [概要设计](docs/design.md)
- [开发计划](docs/development_plan.md)

## 13. 安全说明

真实 API key 存放在 `.env` 中，`.gitignore` 已忽略 `.env`，不会默认上传到 GitHub。

上传前可检查：

```powershell
git status
git check-ignore -v .env
```

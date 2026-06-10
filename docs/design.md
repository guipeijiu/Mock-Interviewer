# 概要设计

## 1. 总体架构

第一版采用前后端分离或轻量前后端组合均可。开发顺序先模块测试，再组装 API，最后接网页 UI。

推荐后端：

- Python
- FastAPI
- Pydantic
- python-dotenv

推荐前端：

- 简易 HTML/CSS/JavaScript，或后续升级 React/Vite

核心模块：

```text
backend/
  main.py
  config.py

  services/
    file_detector.py
    document_parser.py
    ocr_service.py
    vision_service.py
    llm_client.py
    speech_service.py
    profile_service.py
    interview_engine.py
    state_manager.py
    report_service.py

  models/
    material.py
    profile.py
    interview.py
    report.py

  tests_manual/
    test_deepseek_key.py
    test_file_detect.py
    test_document_parse.py
    test_ocr.py
    test_profile_extract.py
    test_question_generation.py
    test_speech.py
    test_interview_loop.py
    test_report.py

storage/
  uploads/
  sessions/
```

## 2. 数据流

```text
上传文件
→ 文件类型检测
→ 文本提取 / OCR / 视觉识别
→ 原始文本归一化
→ 大模型结构化抽取
→ 经历块清洗
→ 创建面试会话
→ 生成第一问
→ 用户语音回答
→ 语音识别
→ 用户确认文本
→ 回答分析
→ 更新面试官状态
→ 生成下一问
→ 达到结束条件
→ 生成报告
```

## 3. 配置设计

`.env` 中保存模型、OCR、语音和存储配置。

关键配置：

```text
LLM_PROVIDER=deepseek
DEEPSEEK_API_KEY=
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

OCR_PROVIDER=disabled
VISION_PROVIDER=disabled
SPEECH_PROVIDER=disabled

MIN_INTERVIEW_QUESTIONS=8
MAX_INTERVIEW_QUESTIONS=15
```

业务代码只依赖统一接口，不直接依赖具体供应商。

## 4. 统一模型接口

### 4.1 LLMClient

负责文本大模型能力。

```python
class LLMClient:
    def chat(self, messages: list[dict], temperature: float = 0.7) -> dict:
        ...

    def extract_profile(self, material_text: str, scenario: str | None) -> dict:
        ...

    def generate_question(self, session: dict) -> dict:
        ...

    def analyze_answer(self, session: dict, answer_text: str) -> dict:
        ...

    def generate_report(self, session: dict) -> dict:
        ...
```

### 4.2 SpeechClient

负责语音识别。

```python
class SpeechClient:
    def transcribe(self, audio_path: str) -> dict:
        return {
            "text": "",
            "language": "zh",
            "duration": 0,
            "confidence": None,
            "provider": ""
        }
```

### 4.3 OCRClient

负责图片 OCR。

```python
class OCRClient:
    def image_to_text(self, image_path: str) -> dict:
        return {
            "text": "",
            "confidence": None,
            "provider": "",
            "warnings": []
        }
```

### 4.4 VisionClient

负责大模型视觉识别，可选。

```python
class VisionClient:
    def parse_image_material(self, image_path: str) -> dict:
        return {
            "raw_text": "",
            "structured_hint": {},
            "provider": ""
        }
```

## 5. 核心数据结构

### 5.1 MaterialParseResult

```json
{
  "file_id": "",
  "file_name": "",
  "file_type": "pdf | docx | image | unknown",
  "parse_method": "text_extract | ocr | vision | mixed",
  "raw_text": "",
  "confidence": null,
  "warnings": []
}
```

### 5.2 ApplicantProfile

```json
{
  "scenario": "job | academic | unknown",
  "identity": {
    "name": "",
    "current_status": "",
    "contact": ""
  },
  "target": {
    "title": "",
    "field": "",
    "organization_type": ""
  },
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

### 5.3 ExperienceBlock

```json
{
  "type": "research | project | internship | work | course | competition | publication | award | activity | other",
  "title": "",
  "organization": "",
  "time_range": "",
  "role": "",
  "description": "",
  "methods": [],
  "tools": [],
  "results": [],
  "keywords": [],
  "evidence": [],
  "possible_questions": [],
  "risk_points": []
}
```

### 5.4 InterviewState

```json
{
  "mood": 60,
  "pressure": 35,
  "skepticism": 40,
  "interest": 70,
  "strictness": 55,
  "depth_preference": 65,
  "question_count": 0,
  "min_questions": 8,
  "max_questions": 15,
  "stage": "opening",
  "covered_topics": [],
  "uncovered_focus": []
}
```

### 5.5 QuestionResult

```json
{
  "question": "",
  "question_type": "opening | experience | technical | research | motivation | pressure | reflection | closing",
  "difficulty": 3,
  "target_experience_id": null,
  "expected_points": [],
  "reason": "",
  "state_delta": {}
}
```

### 5.6 AnswerAnalysis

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
  "should_follow_up": true,
  "state_delta": {
    "mood": 0,
    "pressure": 0,
    "skepticism": 0,
    "interest": 0,
    "strictness": 0,
    "depth_preference": 0
  }
}
```

## 6. 面试调度逻辑

面试调度器每轮决定：

1. 是否结束
2. 当前应提问的问题类型
3. 是否追问上一轮回答
4. 是否切换到新经历或新能力点
5. 是否提高压力或难度

结束条件：

```text
question_count < min_questions:
  不能结束

question_count >= max_questions:
  强制收尾

question_count >= min_questions:
  如果核心经历、动机、技术/科研深度、表达质量已有足够覆盖，可以收尾
```

问题选择策略：

```text
状态驱动 + 覆盖度约束 + 小范围随机
```

## 7. API 设计

### POST /api/material/upload

上传并解析材料。

返回：

```json
{
  "material_id": "",
  "parse_result": {},
  "profile": {}
}
```

### POST /api/interview/start

创建面试会话。

请求：

```json
{
  "material_id": "",
  "scenario": "job | academic",
  "target_hint": ""
}
```

返回：

```json
{
  "session_id": "",
  "state": {},
  "question": {}
}
```

### POST /api/interview/{session_id}/audio

上传语音并转写。

返回：

```json
{
  "transcript": "",
  "confidence": null,
  "provider": ""
}
```

### POST /api/interview/{session_id}/answer

提交确认后的文字回答。

返回：

```json
{
  "analysis": {},
  "state": {},
  "next_question": {},
  "can_finish": false
}
```

### POST /api/interview/{session_id}/finish

结束面试并生成报告。

返回：

```json
{
  "report": {}
}
```

## 8. 前端页面

第一版页面：

1. 上传材料页
2. 场景配置页
3. 面试对话页
4. 报告页

面试对话页元素：

- 面试官状态条：情绪、压力、怀疑、兴趣、严格度
- 当前问题
- 历史问答
- 录音按钮
- 语音识别文本编辑框
- 提交回答按钮
- 结束面试按钮

## 9. 安全与隐私

第一版要求：

- API key 只放 `.env`
- `.env` 不提交
- 上传文件保存在本地 `storage/uploads`
- 会话保存在本地 `storage/sessions`
- 不做用户账号时，默认只服务本机开发

后续如果联网部署，需要增加：

- 文件访问权限
- 上传大小限制
- 文件类型白名单
- 会话隔离
- 日志脱敏
- 材料删除功能

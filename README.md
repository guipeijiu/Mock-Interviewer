# AI Mock Interviewer

基于个人材料的 AI 模拟面试/面谈工具。第一阶段聚焦两个场景：

- 求职面试
- 升学面试，包括申研、申博、导师面谈等

系统目标是让用户上传一份简历或个人材料，自动识别内容、抽取经历块，并由 AI 面试官根据材料、场景和面试官状态动态提问。用户最终通过语音回答，系统完成语音识别、回答分析、追问和面试报告生成。

## 当前阶段

当前准备进入模块测试阶段，优先验证：

1. DeepSeek API key 调用
2. 文件类型检测
3. PDF/Word 文本提取
4. 图片 OCR 或视觉识别
5. 简历/材料结构化抽取
6. 面试问题生成
7. 语音识别接口
8. 回答分析与面试官状态更新
9. 8 轮以上动态面试流程
10. 面试报告生成

## 已完成的开发骨架

- 后端基础包：`backend/`
- 配置读取：`backend/config.py`
- 文件类型检测：`backend/services/file_detector.py`
- PDF/Word 文本解析：`backend/services/document_parser.py`
- OCR 适配器占位：`backend/services/ocr_service.py`
- DeepSeek 文本模型客户端：`backend/services/llm_client.py`
- 语音识别适配器占位：`backend/services/speech_service.py`
- 面试状态与调度基础：`backend/services/state_manager.py`、`backend/services/interview_engine.py`
- 画像抽取服务：`backend/services/profile_service.py`
- 问题生成服务：`backend/services/question_service.py`
- 回答分析服务：`backend/services/answer_service.py`
- 报告生成服务：`backend/services/report_service.py`
- 会话存储：`backend/services/session_store.py`
- FastAPI 入口：`backend/main.py`
- 手动模块测试脚本：`scripts/`

当前环境中 FastAPI、Pydantic、python-docx、Pillow 已可用。`pypdf` 和 `python-multipart` 可能需要联网安装；如果安装失败，可先测试配置、Word 解析、文件检测、画像抽取、问题生成、回答分析和 API 主流程。

如果 `.env` 中没有配置 `DEEPSEEK_API_KEY`，系统会进入开发模式，使用规则逻辑模拟画像、提问、评分和报告，方便先验证流程。

## 文档

- [需求分析](docs/requirements.md)
- [概要设计](docs/design.md)
- [开发计划](docs/development_plan.md)
- [技术方案](docs/technical_solution.md)

## 配置

复制 `.env.example` 为 `.env`，然后填写自己的 API key。

```powershell
Copy-Item .env.example .env
```

`.env` 不应提交到版本管理中。

## 开发运行

安装依赖：

```powershell
python -m pip install -r requirements.txt
```

检查配置：

```powershell
python scripts/manual_test_config.py
```

测试 DeepSeek key：

```powershell
python scripts/manual_test_deepseek.py
```

测试 MiniMax key：

```powershell
python scripts/manual_test_minimax.py
```

MiniMax 国内开放平台 key 通常优先试：

```env
MINIMAX_BASE_URL=https://api.minimaxi.com/v1
```

MiniMax 国际站 key 使用：

```env
MINIMAX_BASE_URL=https://api.minimax.io/v1
```

测试文件类型检测：

```powershell
python scripts/manual_test_file_detect.py .\sample.pdf
```

测试 PDF/Word 文本解析：

```powershell
python scripts/manual_test_document_parse.py .\sample.docx
```

测试 OCR：

```powershell
python scripts/manual_test_ocr.py .\sample.png
```

启用 PaddleOCR 时，`.env` 中应为：

```env
OCR_PROVIDER=paddleocr
OCR_LANGUAGE=ch
```

测试画像抽取：

```powershell
python scripts/manual_test_profile_extract.py
```

测试问题生成：

```powershell
python scripts/manual_test_question_generation.py
```

测试回答分析：

```powershell
python scripts/manual_test_answer_analysis.py
```

测试完整面试循环：

```powershell
python scripts/manual_test_interview_loop.py
```

测试 API 主流程：

```powershell
python scripts/manual_test_api_flow.py
```

测试报告生成：

```powershell
python scripts/manual_test_report.py
```

测试语音识别：

```powershell
python scripts/manual_test_speech.py .\answer.wav
```

测试 MiniMax 面试官语音合成：

```powershell
python scripts/manual_test_tts.py
```

测试完整链路，不带音频回答：

```powershell
python scripts/manual_test_full_chain.py
```

测试完整链路，带用户语音回答和面试官 TTS：

```powershell
python scripts/manual_test_full_chain.py --audio .\answer.wav --tts
```

启动后端：

```powershell
python -m uvicorn backend.main:app --reload
```

健康检查地址：

```text
http://127.0.0.1:8000/api/health
```

打开 UI：

```text
http://127.0.0.1:8000/
```

UI 支持：

- 拖拽材料后直接进入面试
- 面试官问题自动语音播报
- 按 `R` 开始/停止录音
- 录音结束后自动转写、提交、评分、生成下一问
- 字幕默认隐藏，可在右上角开启
- 右上角设置面试轮数区间
- 右上角查看开发者日志
- 右上角查看和清除历史记录
- 面试官头像会根据情绪、压力、怀疑、兴趣、严格度变化
- 结束面试后生成总体评分和分析报告

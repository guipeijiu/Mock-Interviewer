# 开发计划

## 阶段 0：项目骨架

目标：建立后端目录、配置读取、基础依赖和手动测试入口。

产出：

- FastAPI 项目骨架
- `.env` 配置读取
- DeepSeek 客户端基础封装
- `storage/uploads` 和 `storage/sessions`

## 阶段 1：模块测试

### 1. DeepSeek key 测试

目标：确认 `.env` 中 DeepSeek 配置可用。

测试内容：

- 读取 `DEEPSEEK_API_KEY`
- 调用一个最小 chat 请求
- 打印模型返回

### 2. 文件检测测试

目标：判断上传文件类型。

支持：

- `.pdf`
- `.docx`
- `.png`
- `.jpg`
- `.jpeg`

### 3. 文档解析测试

目标：从 PDF/Word 提取文本。

候选依赖：

- PDF：`pypdf` 或 `pdfplumber`
- Word：`python-docx`

### 4. 图片识别测试

目标：图片材料转文本。

本地 OCR 说明：

- Tesseract 需要安装本体程序和语言包
- PaddleOCR 需要安装 Python 包，并可能下载模型
- 如果当前机器没有 OCR 环境，第一版允许将 `OCR_PROVIDER=disabled`

可选路径：

- 先跳过图片模块
- 接入本地 OCR
- 接入大模型视觉

### 5. 申请者画像抽取测试

目标：调用 DeepSeek，把原始文本转换为通用 `ApplicantProfile`。

重点：

- 不强制区分求职/升学字段
- 统一抽取 `experience_blocks`
- 标记 `risk_points`
- 生成 `interview_focus`

### 6. 问题生成测试

目标：基于画像和面试官状态生成下一问。

要求：

- 输出 JSON
- 包含问题类型、难度、预期回答要点
- 能区分求职和升学场景

### 7. 语音识别测试

目标：音频转文字。

第一版先做统一接口，供应商可后续决定。

### 8. 回答分析测试

目标：分析用户回答并更新状态。

输出：

- 表达清晰度
- 技术/科研深度
- 相关性
- 证据充分性
- 改进建议
- 状态变化

### 9. 面试循环测试

目标：模拟至少 8 轮动态面试。

要求：

- 不使用固定 8 题脚本
- 少于 8 题时不能结束
- 最多默认 15 题
- 根据回答质量和状态变化动态追问

### 10. 报告生成测试

目标：生成最终面试报告。

报告包括：

- 总体表现
- 优点
- 主要问题
- 技术/科研深度评价
- 表达评价
- 抗压表现
- 推荐改进
- 下一轮训练建议

## 阶段 2：后端 API 组装

目标：把模块串成可调用 API。

接口：

- `POST /api/material/upload`
- `POST /api/interview/start`
- `POST /api/interview/{session_id}/audio`
- `POST /api/interview/{session_id}/answer`
- `POST /api/interview/{session_id}/finish`

## 阶段 3：简易网页 UI

目标：做一个可用的网站。

页面：

- 上传材料
- 选择场景
- 面试对话
- 面试报告

优先级：

1. 流程跑通
2. 语音录制可用
3. 状态值可视化
4. 报告清晰

## 阶段 4：增强功能

候选功能：

- 面试官语音播报
- 多种面试官人格
- 历史记录
- 报告导出 PDF
- 简历优化建议
- 本地 Whisper
- 大模型视觉识别
- 更细的求职/升学子场景

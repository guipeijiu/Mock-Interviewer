const TXT = {
  init: "\u521d\u59cb\u5316\u4e2d",
  subtitle: "\u5b57\u5e55",
  hideSubtitle: "\u9690\u85cf\u5b57\u5e55",
  showQuestion: "\u95ee\u9898\u6587\u5b57",
  hideQuestion: "\u9690\u85cf\u95ee\u9898",
  chooseFile: "\u8bf7\u5148\u9009\u62e9\u6216\u62d6\u5165\u6750\u6599",
  parsing: "\u89e3\u6790\u4e2d...",
  enter: "\u89e3\u6790\u5e76\u8fdb\u5165\u9762\u8bd5",
  listening: "\u6b63\u5728\u8046\u542c",
  readyRecord: "\u70b9\u51fb\u6216\u6309 R \u5f55\u97f3",
  recordingHint: "\u518d\u6b21\u70b9\u51fb\u7ed3\u675f\uff0c\u672c\u8f6e\u4f1a\u81ea\u52a8\u63d0\u4ea4",
  readyHint: "\u518d\u6b21\u70b9\u51fb\u7ed3\u675f\uff0c\u7cfb\u7edf\u4f1a\u81ea\u52a8\u8f6c\u5199\u5e76\u63d0\u4ea4",
  thinking: "\u6b63\u5728\u7406\u89e3\u4f60\u7684\u56de\u7b54",
  thinkingHint: "\u8f6c\u5199\u3001\u8bc4\u5206\u3001\u8ffd\u95ee\u4f1a\u81ea\u52a8\u5b8c\u6210",
  audioTooSmall: "\u5f55\u97f3\u6587\u4ef6\u8fc7\u5c0f\uff0c\u53ef\u80fd\u6ca1\u6709\u5f55\u5230\u9ea6\u514b\u98ce\u58f0\u97f3",
  unsupportedFile: "\u6682\u65f6\u53ea\u652f\u6301 PDF\u3001Word(.docx)\u3001\u56fe\u7247\u548c TXT",
  fileTooLarge: "\u6587\u4ef6\u8fc7\u5927\uff0c\u8bf7\u6362\u4e00\u4e2a\u66f4\u5c0f\u7684\u7248\u672c\u6216\u5148\u538b\u7f29",
};

const TEXTS = {
  zh: { ...TXT },
  en: {
    init: "Initializing",
    subtitle: "Captions",
    hideSubtitle: "Hide Captions",
    showQuestion: "Question Text",
    hideQuestion: "Hide Question",
    chooseFile: "Please choose or drop your material first",
    parsing: "Parsing...",
    enter: "Parse and Start Interview",
    listening: "Listening",
    readyRecord: "Click or press R to record",
    recordingHint: "Click again to stop. This answer will be submitted automatically.",
    readyHint: "Click again to stop. The system will transcribe and submit automatically.",
    thinking: "Processing your answer",
    thinkingHint: "Transcription, scoring, and follow-up generation are running",
    audioTooSmall: "The recording is too small. Your microphone may not have been captured.",
    unsupportedFile: "Only PDF, Word (.docx), images, and TXT are supported for now",
    fileTooLarge: "The file is too large. Please compress it or choose a smaller file.",
  },
};

const ACCEPTED_EXTENSIONS = [".pdf", ".docx", ".png", ".jpg", ".jpeg", ".txt"];
const MAX_UPLOAD_BYTES = 50 * 1024 * 1024;

const MODE_INFO = {
  pressure:
    "\u9ad8\u538b\u5feb\u8282\u594f\uff1a\u66f4\u7231\u95ee\u7ec6\u8282\u6f0f\u6d1e\u3001\u53cd\u4f8b\u3001\u53d6\u820d\u548c\u5931\u8d25\u7ecf\u5386\u3002\u559c\u6b22\u4f60\u5148\u7ed3\u8bba\uff0c\u518d\u7528\u6570\u636e\u3001\u8d23\u4efb\u8fb9\u754c\u548c\u590d\u76d8\u6491\u4f4f\u3002",
  deep_dive:
    "\u6280\u672f/\u79d1\u7814\u6df1\u6316\uff1a\u56f4\u7ed5\u9879\u76ee\u6216\u79d1\u7814\u7ecf\u5386\u8ffd\u95ee\u65b9\u6cd5\u3001\u5b9e\u73b0\u3001\u5b9e\u9a8c\u3001\u6d88\u878d\u548c\u5c40\u9650\u3002\u559c\u6b22\u6e05\u6670\u7684\u95ee\u9898\u5b9a\u4e49\u3001\u6280\u672f\u8def\u7ebf\u548c\u53ef\u9a8c\u8bc1\u7ed3\u679c\u3002",
  friendly:
    "\u53cb\u597d\u5f15\u5bfc\uff1a\u5148\u5e2e\u4f60\u628a\u7ecf\u5386\u8bf4\u987a\uff0c\u518d\u6162\u6162\u52a0\u96be\u3002\u559c\u6b22\u771f\u5b9e\u52a8\u673a\u3001\u6210\u957f\u8def\u5f84\u548c\u80fd\u8ba9\u4eba\u542c\u61c2\u7684\u6545\u4e8b\u7ebf\u3002",
  mixed:
    "\u7efc\u5408\u968f\u673a\uff1a\u6280\u672f\u9898\u3001\u538b\u529b\u9898\u3001\u52a8\u673a\u9898\u548c\u884c\u4e3a\u9898\u6df7\u5408\u51fa\u73b0\u3002\u559c\u6b22\u7ed3\u6784\u5316\u56de\u7b54\uff0c\u4e5f\u4f1a\u6839\u636e\u72b6\u6001\u7a81\u7136\u5207\u6362\u653b\u51fb\u89d2\u5ea6\u3002",
};

const PERSONA_INFO = {
  tech_lead:
    "\u5927\u5382\u6280\u672f\u9762\uff1a\u5173\u5fc3\u5de5\u7a0b\u843d\u5730\u3001\u590d\u6742\u5ea6\u3001\u6027\u80fd\u3001\u53ef\u7ef4\u62a4\u6027\u548c\u4f60\u7684\u771f\u5b9e\u8d21\u732e\u3002\u559c\u6b22\u6709\u6743\u8861\u3001\u6709\u6307\u6807\u3001\u80fd\u62c6\u95ee\u9898\u7684\u56de\u7b54\u3002",
  cold_mentor:
    "\u51b7\u9762\u5bfc\u5e08\uff1a\u5173\u5fc3\u7814\u7a76\u95ee\u9898\u662f\u5426\u503c\u5f97\u505a\u3001\u65b9\u6cd5\u662f\u5426\u7ad9\u5f97\u4f4f\u3001\u4f60\u662f\u5426\u6709\u81ea\u4e3b\u7814\u7a76\u80fd\u529b\u3002\u559c\u6b22\u8c26\u865a\u4f46\u4e0d\u865a\u7684\u5b66\u672f\u8868\u8fbe\u3002",
  pressure_hr:
    "\u538b\u529b HR\uff1a\u7231\u95ee\u52a8\u673a\u3001\u7a33\u5b9a\u6027\u3001\u77db\u76fe\u3001\u5931\u8d25\u3001\u85aa\u8d44/\u9009\u62e9\u548c\u8fb9\u754c\u611f\u3002\u559c\u6b22\u76f4\u9762\u95ee\u9898\u3001\u4e0d\u8f6c\u79fb\u8bdd\u9898\u3001\u6709\u81ea\u6211\u8ba4\u77e5\u7684\u56de\u7b54\u3002",
  friendly_senior:
    "\u53cb\u597d\u5b66\u957f/\u5b66\u59d0\uff1a\u66f4\u50cf\u771f\u5b9e\u7ecf\u9a8c\u4ea4\u6d41\uff0c\u7231\u95ee\u7ecf\u5386\u8109\u7edc\u3001\u9009\u62e9\u539f\u56e0\u548c\u672a\u6765\u8ba1\u5212\u3002\u559c\u6b22\u81ea\u7136\u3001\u771f\u8bda\u3001\u80fd\u8865\u5145\u7ec6\u8282\u7684\u56de\u7b54\u3002",
};

const MODE_INFO_EN = {
  pressure:
    "High-pressure pace: focuses on weak spots, counterexamples, trade-offs, and failures. Strong answers start with a conclusion and back it with evidence, responsibility boundaries, and reflection.",
  deep_dive:
    "Technical/research deep dive: asks about methods, implementation, experiments, ablations, and limitations. Strong answers define the problem clearly and provide verifiable results.",
  friendly:
    "Friendly guidance: helps you clarify your story first, then gradually increases difficulty. Strong answers are sincere, concrete, and easy to follow.",
  mixed:
    "Mixed random: technical, pressure, motivation, and behavioral questions are interleaved. The interviewer may switch angles based on your state.",
};

const PERSONA_INFO_EN = {
  tech_lead:
    "Tech Lead: cares about engineering impact, complexity, performance, maintainability, and your real contribution. Prefers trade-offs, metrics, and problem decomposition.",
  cold_mentor:
    "Cold Academic Mentor: cares whether the research problem is worth doing, whether the method stands up, and whether you can research independently.",
  pressure_hr:
    "Pressure HR: asks about motivation, stability, conflict, failure, choices, and boundaries. Prefers direct answers with self-awareness.",
  friendly_senior:
    "Friendly Senior: feels like a realistic peer conversation, but still follows up on details. Prefers natural, honest, specific answers.",
};

const appState = {
  profile: null,
  sessionId: null,
  currentQuestion: null,
  currentMetrics: null,
  previousMetrics: null,
  mediaRecorder: null,
  audioChunks: [],
  audioBlob: null,
  captionsVisible: false,
  questionTextVisible: false,
  autoSpeak: true,
  canFinish: false,
  lastPayload: null,
  effectTimer: null,
  pendingFile: null,
  recordStartedAt: 0,
  recordTimer: null,
  audioContext: null,
  audioAnalyser: null,
  volumeFrame: null,
  volumeData: null,
  language: "zh",
};

const els = {
  systemLine: document.querySelector("#systemLine"),
  languageToggle: document.querySelector("#languageToggle"),
  captionToggle: document.querySelector("#captionToggle"),
  questionTextToggle: document.querySelector("#questionTextToggle"),
  settingsToggle: document.querySelector("#settingsToggle"),
  recordsToggle: document.querySelector("#recordsToggle"),
  developerToggle: document.querySelector("#developerToggle"),
  uploadView: document.querySelector("#uploadView"),
  interviewView: document.querySelector("#interviewView"),
  dropZone: document.querySelector("#dropZone"),
  dropIcon: document.querySelector("#dropIcon"),
  materialFile: document.querySelector("#materialFile"),
  fileName: document.querySelector("#fileName"),
  scenarioSelect: document.querySelector("#scenarioSelect"),
  targetInput: document.querySelector("#targetInput"),
  materialCacheSelect: document.querySelector("#materialCacheSelect"),
  refreshMaterialsButton: document.querySelector("#refreshMaterialsButton"),
  clearMaterialsButton: document.querySelector("#clearMaterialsButton"),
  enterButton: document.querySelector("#enterButton"),
  metrics: document.querySelector("#metrics"),
  avatar: document.querySelector("#avatar"),
  rewardDeck: document.querySelector("#rewardDeck"),
  quipBubble: document.querySelector("#quipBubble"),
  roundLine: document.querySelector("#roundLine"),
  questionCard: document.querySelector("#questionCard"),
  questionText: document.querySelector("#questionText"),
  questionAudio: document.querySelector("#questionAudio"),
  recordButton: document.querySelector("#recordButton"),
  recordTitle: document.querySelector("#recordTitle"),
  recordHint: document.querySelector("#recordHint"),
  volumeMeter: document.querySelector("#volumeMeter"),
  volumeFill: document.querySelector("#volumeFill"),
  captionPanel: document.querySelector("#captionPanel"),
  captionLog: document.querySelector("#captionLog"),
  clearCaptionButton: document.querySelector("#clearCaptionButton"),
  reportPanel: document.querySelector("#reportPanel"),
  reportBox: document.querySelector("#reportBox"),
  finishButton: document.querySelector("#finishButton"),
  resetButton: document.querySelector("#resetButton"),
  settingsPanel: document.querySelector("#settingsPanel"),
  recordsPanel: document.querySelector("#recordsPanel"),
  developerPanel: document.querySelector("#developerPanel"),
  minQuestionsInput: document.querySelector("#minQuestionsInput"),
  maxQuestionsInput: document.querySelector("#maxQuestionsInput"),
  modeSelect: document.querySelector("#modeSelect"),
  modeDescription: document.querySelector("#modeDescription"),
  personaSelect: document.querySelector("#personaSelect"),
  personaDescription: document.querySelector("#personaDescription"),
  replayQuestionButton: document.querySelector("#replayQuestionButton"),
  autoSpeakInput: document.querySelector("#autoSpeakInput"),
  defaultCaptionsInput: document.querySelector("#defaultCaptionsInput"),
  showQuestionTextInput: document.querySelector("#showQuestionTextInput"),
  refreshRecordsButton: document.querySelector("#refreshRecordsButton"),
  clearRecordsButton: document.querySelector("#clearRecordsButton"),
  recordsList: document.querySelector("#recordsList"),
  sessionLine: document.querySelector("#sessionLine"),
  snapshotButton: document.querySelector("#snapshotButton"),
  clearLogButton: document.querySelector("#clearLogButton"),
  developerLog: document.querySelector("#developerLog"),
  toast: document.querySelector("#toast"),
};

function toast(message) {
  els.toast.textContent = message;
  els.toast.classList.add("is-visible");
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => els.toast.classList.remove("is-visible"), 2600);
}

function log(title, payload) {
  const stamp = new Date().toLocaleTimeString();
  els.developerLog.textContent =
    `[${stamp}] ${title}\n${JSON.stringify(payload, null, 2)}\n\n` + els.developerLog.textContent;
}

async function api(path, options = {}) {
  const response = await fetch(path, options);
  const contentType = response.headers.get("content-type") || "";
  const data = contentType.includes("application/json") ? await response.json() : await response.text();
  if (!response.ok) {
    throw new Error(errorMessage(data, response.status));
  }
  return data;
}

function errorMessage(data, status) {
  if (!data) return `HTTP ${status}`;
  if (typeof data === "string") return data || `HTTP ${status}`;
  const detail = data.detail ?? data.message ?? data.error ?? data;
  if (typeof detail === "string") return detail;
  try {
    return JSON.stringify(detail, null, 2);
  } catch {
    return `HTTP ${status}`;
  }
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function showPanel(id) {
  document.querySelectorAll(".side-panel").forEach((panel) => panel.classList.remove("is-open"));
  document.querySelector(`#${id}`).classList.add("is-open");
}

function closePanel(id) {
  document.querySelector(`#${id}`).classList.remove("is-open");
}

function isEnglish() {
  return appState.language === "en";
}

function setText(selector, value) {
  const node = document.querySelector(selector);
  if (node) node.textContent = value;
}

function setOptionText(select, values) {
  if (!select) return;
  [...select.options].forEach((option) => {
    if (values[option.value]) option.textContent = values[option.value];
  });
}

function applyLanguage() {
  Object.assign(TXT, TEXTS[appState.language]);
  document.documentElement.lang = isEnglish() ? "en" : "zh-CN";
  els.languageToggle.textContent = isEnglish() ? "ZH" : "EN";
  setText("#settingsToggle", isEnglish() ? "Settings" : "\u8bbe\u7f6e");
  setText("#recordsToggle", isEnglish() ? "Records" : "\u8bb0\u5f55");
  setText("#developerToggle", isEnglish() ? "Developer" : "\u5f00\u53d1\u8005");
  setText(".upload-copy h2", isEnglish() ? "Ready for an AI grilling?" : "\u51c6\u5907\u597d\u63a5\u53d7AI\u7684\u62f7\u6253\u4e86\u5417");
  setText(
    ".upload-copy p",
    isEnglish()
      ? "Drop your resume or application material here. The system will parse it and start an end-to-end mock interview."
      : "\u628a\u6750\u6599\u62d6\u8fdb\u6765\u3002\u7cfb\u7edf\u4f1a\u89e3\u6790\u7b80\u5386\u6216\u7533\u8bf7\u6750\u6599\uff0c\u76f4\u63a5\u8fdb\u5165\u7aef\u5230\u7aef\u6a21\u62df\u9762\u8bd5\u3002"
  );
  setText("#fileName", appState.pendingFile ? els.fileName.textContent : isEnglish() ? "Drop or choose a file" : "\u62d6\u62fd\u6216\u9009\u62e9\u6587\u4ef6");
  setText(".quick-config label:nth-child(1) span", isEnglish() ? "Scenario" : "\u573a\u666f");
  setText(".quick-config label:nth-child(2) span", isEnglish() ? "Target" : "\u76ee\u6807");
  setText(".cache-field span", isEnglish() ? "Use parsed material" : "\u4f7f\u7528\u5df2\u89e3\u6790\u6750\u6599");
  setText("#refreshMaterialsButton", isEnglish() ? "Refresh Cache" : "\u5237\u65b0\u7f13\u5b58");
  setText("#clearMaterialsButton", isEnglish() ? "Clear Cache" : "\u6e05\u7a7a\u7f13\u5b58");
  setText(".interview-setup label:nth-child(1) span", isEnglish() ? "Interview Mode" : "\u8bad\u7ec3\u6a21\u5f0f");
  setText(".interview-setup label:nth-child(2) span", isEnglish() ? "Interviewer Persona" : "\u9762\u8bd5\u5b98\u4eba\u683c");
  setOptionText(els.scenarioSelect, isEnglish() ? { job: "Job Interview", academic: "Academic Interview", unknown: "General Interview" } : { job: "\u6c42\u804c\u9762\u8bd5", academic: "\u5347\u5b66\u9762\u8bd5", unknown: "\u901a\u7528\u9762\u8c08" });
  setOptionText(els.modeSelect, isEnglish() ? { pressure: "Pressure Interview", deep_dive: "Technical / Research Deep Dive", friendly: "Friendly Guidance", mixed: "Mixed Random" } : { pressure: "\u538b\u529b\u9762", deep_dive: "\u6280\u672f/\u79d1\u7814\u6df1\u6316", friendly: "\u53cb\u597d\u5f15\u5bfc", mixed: "\u7efc\u5408\u968f\u673a" });
  setOptionText(els.personaSelect, isEnglish() ? { tech_lead: "Tech Lead", cold_mentor: "Cold Academic Mentor", pressure_hr: "Pressure HR", friendly_senior: "Friendly Senior" } : { tech_lead: "\u5927\u5382\u6280\u672f\u9762", cold_mentor: "\u51b7\u9762\u5bfc\u5e08", pressure_hr: "\u538b\u529b HR", friendly_senior: "\u53cb\u597d\u5b66\u957f/\u5b66\u59d0" });
  refreshMaterialCacheLabels();
  if (!appState.sessionId) els.enterButton.textContent = TXT.enter;
  setText("#recordTitle", TXT.readyRecord);
  setText("#recordHint", TXT.readyHint);
  setText(".caption-head h2", isEnglish() ? "Captions" : "\u5b57\u5e55");
  setText("#clearCaptionButton", isEnglish() ? "Clear" : "\u6e05\u7a7a");
  setText("#reportPanel h2", isEnglish() ? "Interview Report" : "\u9762\u8bd5\u62a5\u544a");
  setText("#finishButton", isEnglish() ? "Finish and Generate Report" : "\u7ed3\u675f\u5e76\u751f\u6210\u62a5\u544a");
  setText("#resetButton", isEnglish() ? "Restart" : "\u91cd\u65b0\u5f00\u59cb");
  setText("#replayQuestionButton", isEnglish() ? "Replay Interviewer Question" : "\u64ad\u653e\u9762\u8bd5\u5b98\u95ee\u9898");
  if (!appState.sessionId) {
    setText("#roundLine", isEnglish() ? "Waiting for the first question" : "\u7b49\u5f85\u7b2c\u4e00\u95ee");
    setText("#questionText", isEnglish() ? "The interview is about to start." : "\u9762\u8bd5\u5373\u5c06\u5f00\u59cb\u3002");
    setText("#quipBubble", isEnglish() ? "I will keep following up based on your answers." : "\u6211\u4f1a\u6839\u636e\u4f60\u7684\u56de\u7b54\u7ee7\u7eed\u8ffd\u95ee\u3002");
  }
  setText("#settingsPanel .panel-head h2", isEnglish() ? "Settings" : "\u8bbe\u7f6e");
  setText("#settingsPanel .panel-head p", isEnglish() ? "Interview parameters" : "\u672c\u573a\u9762\u8bd5\u53c2\u6570");
  setText("#settingsPanel .panel-body label:nth-child(1) span", isEnglish() ? "Minimum questions" : "\u6700\u5c11\u8f6e\u6570");
  setText("#settingsPanel .panel-body label:nth-child(2) span", isEnglish() ? "Maximum questions" : "\u6700\u591a\u8f6e\u6570");
  setText("#settingsPanel .switch-row:nth-child(3) span", isEnglish() ? "Auto-play interviewer voice" : "\u81ea\u52a8\u64ad\u653e\u9762\u8bd5\u5b98\u8bed\u97f3");
  setText("#settingsPanel .switch-row:nth-child(4) span", isEnglish() ? "Show captions by default" : "\u9ed8\u8ba4\u663e\u793a\u5b57\u5e55");
  setText("#settingsPanel .switch-row:nth-child(5) span", isEnglish() ? "Show question text" : "\u663e\u793a\u95ee\u9898\u6587\u5b57");
  setText("#recordsPanel .panel-head h2", isEnglish() ? "Records" : "\u8bb0\u5f55");
  setText("#recordsPanel .panel-head p", isEnglish() ? "Past sessions" : "\u5386\u53f2\u4f1a\u8bdd");
  setText("#refreshRecordsButton", isEnglish() ? "Refresh" : "\u5237\u65b0");
  setText("#clearRecordsButton", isEnglish() ? "Clear All" : "\u6e05\u9664\u5168\u90e8");
  setText("#developerPanel .panel-head h2", isEnglish() ? "Developer" : "\u5f00\u53d1\u8005");
  if (!appState.sessionId) setText("#sessionLine", isEnglish() ? "No session" : "\u65e0\u4f1a\u8bdd");
  setText("#snapshotButton", isEnglish() ? "Snapshot" : "\u5feb\u7167");
  setText("#clearLogButton", isEnglish() ? "Clear" : "\u6e05\u7a7a");
  setCaptionVisibility(appState.captionsVisible);
  setQuestionTextVisibility(appState.questionTextVisible);
  updateInterviewDescriptions();
  refreshQuipLanguage();
  if (appState.currentMetrics) updateMetrics(appState.currentMetrics);
}

function refreshQuipLanguage() {
  if (appState.lastPayload?.analysis && appState.lastPayload?.state) {
    showQuip(quipFromAnalysis(appState.lastPayload.analysis, appState.lastPayload.state), moodFromTurn(appState.lastPayload.analysis, appState.lastPayload.state));
    return;
  }
  els.quipBubble.textContent = isEnglish()
    ? "I will keep following up based on your answers."
    : "\u6211\u4f1a\u6839\u636e\u4f60\u7684\u56de\u7b54\u7ee7\u7eed\u8ffd\u95ee\u3002";
}

function setUploading(isBusy) {
  els.enterButton.disabled = isBusy;
  els.enterButton.textContent = isBusy ? TXT.parsing : TXT.enter;
}

function setDropComplete(fileName) {
  els.fileName.textContent = fileName || (isEnglish() ? "File selected" : "\u5df2\u9009\u62e9\u6587\u4ef6");
  els.dropZone.classList.add("has-file");
}

function clearFileChoice() {
  appState.pendingFile = null;
  els.materialFile.value = "";
  els.fileName.textContent = isEnglish() ? "Drop or choose a file" : "\u62d6\u62fd\u6216\u9009\u62e9\u6587\u4ef6";
  els.dropZone.classList.remove("has-file");
}

function clearCacheChoice() {
  if (els.materialCacheSelect.value) els.materialCacheSelect.value = "";
}

function validateMaterialFile(file) {
  if (!file) return TXT.chooseFile;
  const lowerName = file.name.toLowerCase();
  const ok = ACCEPTED_EXTENSIONS.some((ext) => lowerName.endsWith(ext));
  if (!ok) return TXT.unsupportedFile;
  if (file.size > MAX_UPLOAD_BYTES) return TXT.fileTooLarge;
  return "";
}

function setRecording(isRecording) {
  els.recordButton.classList.toggle("is-recording", isRecording);
  els.recordTitle.textContent = isRecording ? TXT.listening : TXT.readyRecord;
  els.recordHint.textContent = isRecording ? TXT.recordingHint : TXT.readyHint;
  clearInterval(appState.recordTimer);
  appState.recordTimer = null;
  if (isRecording) {
    appState.recordStartedAt = Date.now();
    appState.recordTimer = setInterval(() => {
      const seconds = Math.floor((Date.now() - appState.recordStartedAt) / 1000);
      els.recordHint.textContent = isEnglish()
        ? `Recorded ${seconds}s. Click again to stop and submit.`
        : `\u5df2\u5f55\u5236 ${seconds}s\uff0c\u518d\u6b21\u70b9\u51fb\u7ed3\u675f\u5e76\u63d0\u4ea4`;
    }, 500);
  }
}

function updateInterviewDescriptions() {
  const modes = isEnglish() ? MODE_INFO_EN : MODE_INFO;
  const personas = isEnglish() ? PERSONA_INFO_EN : PERSONA_INFO;
  if (els.modeDescription) els.modeDescription.textContent = modes[els.modeSelect.value] || "";
  if (els.personaDescription) els.personaDescription.textContent = personas[els.personaSelect.value] || "";
}

function startVolumeMeter(stream) {
  stopVolumeMeter();
  const AudioContextClass = window.AudioContext || window.webkitAudioContext;
  if (!AudioContextClass || !els.volumeFill || !els.volumeMeter) return;

  try {
    appState.audioContext = new AudioContextClass();
    appState.audioAnalyser = appState.audioContext.createAnalyser();
    appState.audioAnalyser.fftSize = 1024;
    appState.volumeData = new Uint8Array(appState.audioAnalyser.fftSize);
    const source = appState.audioContext.createMediaStreamSource(stream);
    source.connect(appState.audioAnalyser);
  } catch (error) {
    log("volume meter error", { message: error.message });
    stopVolumeMeter();
    return;
  }

  const tick = () => {
    if (!appState.audioAnalyser || !appState.volumeData) return;
    appState.audioAnalyser.getByteTimeDomainData(appState.volumeData);
    let sum = 0;
    for (const value of appState.volumeData) {
      const centered = value - 128;
      sum += centered * centered;
    }
    const rms = Math.sqrt(sum / appState.volumeData.length);
    const percent = Math.max(0, Math.min(100, Math.round(rms * 5.5)));
    els.volumeFill.style.width = `${percent}%`;
    els.volumeMeter.classList.toggle("is-hot", percent > 68);
    appState.volumeFrame = requestAnimationFrame(tick);
  };
  tick();
}

function stopVolumeMeter() {
  if (appState.volumeFrame) cancelAnimationFrame(appState.volumeFrame);
  appState.volumeFrame = null;
  if (appState.audioContext) appState.audioContext.close().catch(() => {});
  appState.audioContext = null;
  appState.audioAnalyser = null;
  appState.volumeData = null;
  if (els.volumeFill) els.volumeFill.style.width = "0%";
  if (els.volumeMeter) els.volumeMeter.classList.remove("is-hot");
}

function setCaptionVisibility(visible) {
  appState.captionsVisible = visible;
  els.captionPanel.classList.toggle("is-hidden", !visible);
  els.captionToggle.textContent = visible ? TXT.hideSubtitle : TXT.subtitle;
}

function setQuestionTextVisibility(visible) {
  appState.questionTextVisible = visible;
  els.questionCard.classList.toggle("question-hidden", !visible);
  els.questionTextToggle.textContent = visible ? TXT.hideQuestion : TXT.showQuestion;
  els.showQuestionTextInput.checked = visible;
}

function metricLevel(key, value) {
  const goodWhenHigh = key === "mood" || key === "interest";
  if (goodWhenHigh) {
    if (value >= 70) return "good";
    if (value >= 45) return "warn";
    return "bad";
  }
  if (value >= 70) return "bad";
  if (value >= 45) return "warn";
  return "good";
}

function isGoodMetricDelta(key, delta) {
  if (!delta) return false;
  const goodWhenHigh = key === "mood" || key === "interest";
  return goodWhenHigh ? delta > 0 : delta < 0;
}

function metricHint(key) {
  const hints = isEnglish() ? {
    mood: "Higher mood means the interviewer is more convinced by your answer.",
    pressure: "Higher pressure means the follow-up will be more direct and intense.",
    skepticism: "Higher doubt means you need stronger evidence for contribution and authenticity.",
    interest: "Higher interest means the interviewer wants to dig deeper into your strengths.",
    strictness: "Higher strictness means the interviewer expects metrics, evidence, baselines, and boundaries.",
  } : {
    mood: "\u60c5\u7eea\u8d8a\u9ad8\uff0c\u4ee3\u8868\u9762\u8bd5\u5b98\u8d8a\u8ba4\u53ef\u4f60\u7684\u56de\u7b54",
    pressure: "\u538b\u529b\u8d8a\u9ad8\uff0c\u4ee3\u8868\u8ffd\u95ee\u4f1a\u66f4\u76f4\u63a5\u3001\u66f4\u6709\u538b\u8feb\u611f",
    skepticism: "\u6000\u7591\u8d8a\u9ad8\uff0c\u4ee3\u8868\u66f4\u9700\u8981\u4f60\u8bc1\u660e\u4e2a\u4eba\u8d21\u732e\u548c\u7ecf\u5386\u542b\u91d1\u91cf",
    interest: "\u5174\u8da3\u8d8a\u9ad8\uff0c\u4ee3\u8868\u9762\u8bd5\u5b98\u66f4\u60f3\u6df1\u6316\u4f60\u7684\u4eae\u70b9",
    strictness: "\u4e25\u683c\u8d8a\u9ad8\uff0c\u4ee3\u8868\u8d8a\u8981\u6c42\u6307\u6807\u3001\u8bc1\u636e\u3001baseline\u548c\u8fb9\u754c",
  };
  return hints[key] || "";
}

function updateMetrics(metrics, animate = false) {
  appState.previousMetrics = appState.currentMetrics;
  appState.currentMetrics = metrics;
  const entries = [
    [isEnglish() ? "Mood" : "\u60c5\u7eea", metrics?.mood ?? 0, "mood"],
    [isEnglish() ? "Pressure" : "\u538b\u529b", metrics?.pressure ?? 0, "pressure"],
    [isEnglish() ? "Doubt" : "\u6000\u7591", metrics?.skepticism ?? 0, "skepticism"],
    [isEnglish() ? "Interest" : "\u5174\u8da3", metrics?.interest ?? 0, "interest"],
    [isEnglish() ? "Strictness" : "\u4e25\u683c", metrics?.strictness ?? 0, "strictness"],
  ];
  els.metrics.innerHTML = entries
    .map(([label, value, key]) => {
      const previous = appState.previousMetrics?.[key];
      const delta = previous === undefined ? 0 : value - previous;
      const arrow = delta > 0 ? "\u2191" : delta < 0 ? "\u2193" : "\u00b7";
      const effectClass = animate && delta !== 0 ? (isGoodMetricDelta(key, delta) ? "buff" : "debuff") : "";
      const signed = delta > 0 ? `+${delta}` : `${delta}`;
      return `<div class="metric ${metricLevel(key, value)} ${effectClass}" data-delta="${signed}" title="${escapeHtml(metricHint(key))}"><span>${label}</span><strong>${value}</strong><em class="delta">${arrow}</em></div>`;
    })
    .join("");
  updateAvatar(metrics, animate);
  if (animate) burstMetricEffects(metrics);
}

function updateAvatar(metrics, animate = false) {
  els.avatar.className = "avatar neutral";
  if (!metrics) return;
  if (metrics.pressure >= 65 || metrics.strictness >= 70) els.avatar.classList.add("tense");
  else if (metrics.skepticism >= 65) els.avatar.classList.add("skeptical");
  else if (metrics.mood >= 68 || metrics.interest >= 78) els.avatar.classList.add("pleased");
  if (animate) {
    els.avatar.classList.add("reacting");
    clearTimeout(updateAvatar.timer);
    updateAvatar.timer = setTimeout(() => els.avatar.classList.remove("reacting"), 900);
  }
}

function quipFromAnalysis(analysis, state) {
  const problems = analysis?.problems || [];
  const good = analysis?.good_points || [];
  if (isEnglish()) {
    const spicy = [
      "That sounded like an abstract trying to sprint through an elevator pitch, but I still need hard evidence.",
      "I heard effort, but the evidence is still warming up backstage.",
      "The direction is fine, but what you gave me was more atmosphere than proof.",
    ];
    const praise = [
      "Now this is starting to sound like a real candidate. I am going to dig deeper.",
      "Good, finally not pure abstraction-driven development.",
      "That line can hold up, but I want to see whether it survives pressure.",
    ];
    if (problems.length && state?.pressure >= 62) return `${pick(spicy)} ${problems[0]}`;
    if (problems.length) return `Let me challenge this part first: ${problems[0]}`;
    if (good.length && state?.interest >= 76) return `${pick(praise)} ${good[0]}`;
    if (good.length) return `This earns points: ${good[0]}`;
    if (state?.pressure >= 65) return pick(spicy);
    if (state?.interest >= 80) return pick(praise);
    return "Alright, no crash landing. Next question, I am changing the angle.";
  }
  const spicy = [
    "\u4f60\u8fd9\u6bb5\u50cf\u662f\u628a\u8bba\u6587\u6458\u8981\u585e\u8fdb\u7535\u68af\u91cc\u8bb2\u5b8c\u4e86\uff0c\u4f46\u8fd8\u5dee\u4e00\u4e2a\u786c\u6307\u6807\u3002",
    "\u6211\u542c\u5230\u4e86\u52aa\u529b\uff0c\u4f46\u8bc1\u636e\u8fd8\u5728\u8def\u4e0a\u8dd1\u6b65\u3002",
    "\u65b9\u5411\u662f\u5bf9\u7684\uff0c\u4f46\u4f60\u521a\u624d\u7ed9\u6211\u7684\u4e0d\u662f\u9524\u5b50\uff0c\u662f\u6c14\u6c1b\u7ec4\u3002",
  ];
  const praise = [
    "\u8fd9\u4e0b\u6709\u70b9\u50cf\u5019\u9009\u4eba\u4e86\uff0c\u6211\u51c6\u5907\u5f80\u6df1\u5904\u6316\u3002",
    "\u4e0d\u9519\uff0c\u7ec8\u4e8e\u4e0d\u662f\u7eaf\u62bd\u8c61\u9a71\u52a8\u4e86\u3002",
    "\u8fd9\u53e5\u80fd\u6253\uff0c\u4f46\u6211\u8fd8\u60f3\u770b\u5b83\u80fd\u4e0d\u80fd\u6297\u538b\u3002",
  ];
  if (problems.length && state?.pressure >= 62) return `${pick(spicy)} ${problems[0]}`;
  if (problems.length) return `\u6211\u5148\u5361\u4e00\u4e0b\u8fd9\u91cc\uff1a${problems[0]}`;
  if (good.length && state?.interest >= 76) return `${pick(praise)} ${good[0]}`;
  if (good.length) return `\u8fd9\u70b9\u52a0\u5206\uff1a${good[0]}`;
  if (state?.pressure >= 65) return pick(spicy);
  if (state?.interest >= 80) return pick(praise);
  return "\u884c\uff0c\u6ca1\u5782\u76f4\u5760\u673a\u3002\u4e0b\u4e00\u95ee\u6211\u8981\u6362\u4e2a\u89d2\u5ea6\u62f7\u4e00\u4e0b\u3002";
}

function pick(items) {
  return items[Math.floor(Math.random() * items.length)];
}

function showQuip(text, mood = "neutral") {
  els.quipBubble.textContent = text;
  els.quipBubble.classList.remove("quip-pop", "quip-burn", "quip-praise");
  void els.quipBubble.offsetWidth;
  if (mood === "burn") els.quipBubble.classList.add("quip-burn");
  if (mood === "praise") els.quipBubble.classList.add("quip-praise");
  els.quipBubble.classList.add("quip-pop");
}

function showRewards(rewards = []) {
  if (!rewards.length) {
    els.rewardDeck.innerHTML = "";
    return;
  }
  els.rewardDeck.innerHTML = rewards
    .slice(0, 4)
    .map((reward, index) => {
      const deltas = Object.entries(reward.state_delta || {})
        .map(([key, value]) => `${value > 0 ? "+" : ""}${value} ${metricName(key)}`)
        .join(" ");
      const rewardText = rewardCopy(reward);
      return `<div class="reward-card ${escapeHtml(reward.kind || "neutral")}" style="--reward-delay:${index * 90}ms"><strong>${escapeHtml(rewardText.title)}</strong><span>${escapeHtml(rewardText.detail)}</span><em>${escapeHtml(deltas)}</em></div>`;
    })
    .join("");
  clearTimeout(showRewards.timer);
  showRewards.timer = setTimeout(() => {
    els.rewardDeck.innerHTML = "";
  }, 40000);
}

function rewardCopy(reward) {
  if (!isEnglish()) return { title: reward.title || "", detail: reward.detail || "" };
  const copies = {
    evidence_crit: ["Evidence Hit", "Your metrics, experiment, or personal contribution landed. The interviewer cannot dismiss it with doubt alone."],
    logic_combo: [reward.title?.includes("x") ? `Logic Combo ${reward.title.match(/x\d+/)?.[0] || ""}` : "Logic Combo", "Structure, depth, and relevance are online at the same time. The interviewer is listening seriously."],
    pressure_break: ["Pressure Break", "The pressure did not scatter your answer. You held this round together."],
    recovery: ["Recovery Bonus", "You repaired a weak previous round. That matters in a real interview."],
    research_flavor: ["Research Signal", "Your problem awareness, method, or experimental evidence is starting to take shape."],
    deep_dive_bonus: ["Deep Dive Works", "You did not stop at the title. The technical details are becoming followable."],
    vague_warning: ["Vagueness Warning", "The keywords are there, but evidence, boundaries, or results have not landed yet."],
    encouragement: ["Warm-up Success", "In friendly mode, a clear main thread earns you momentum first."],
    steady: ["Steady Performance", "No big highlight yet, but no obvious crash either. Keep moving."],
  };
  const item = copies[reward.id] || [reward.title || "Event", reward.detail || ""];
  return { title: item[0], detail: item[1] };
}

function metricName(key) {
  const names = {
    mood: isEnglish() ? "Mood" : "\u60c5\u7eea",
    pressure: isEnglish() ? "Pressure" : "\u538b\u529b",
    skepticism: isEnglish() ? "Doubt" : "\u6000\u7591",
    interest: isEnglish() ? "Interest" : "\u5174\u8da3",
    strictness: isEnglish() ? "Strictness" : "\u4e25\u683c",
    depth_preference: isEnglish() ? "Depth" : "\u6df1\u6316",
  };
  return names[key] || key;
}

function moodFromTurn(analysis, state) {
  if ((analysis?.problems || []).length || state?.pressure >= 65 || state?.skepticism >= 65) return "burn";
  if ((analysis?.good_points || []).length || state?.interest >= 78) return "praise";
  return "neutral";
}

function burstMetricEffects(metrics) {
  clearTimeout(appState.effectTimer);
  document.querySelectorAll(".floating-effect").forEach((node) => node.remove());
  const keys = [
    ["mood", isEnglish() ? "Mood" : "\u60c5\u7eea"],
    ["pressure", isEnglish() ? "Pressure" : "\u538b\u529b"],
    ["skepticism", isEnglish() ? "Doubt" : "\u6000\u7591"],
    ["interest", isEnglish() ? "Interest" : "\u5174\u8da3"],
    ["strictness", isEnglish() ? "Strictness" : "\u4e25\u683c"],
  ];
  const effects = [];
  for (const [key, label] of keys) {
    const previous = appState.previousMetrics?.[key];
    const current = metrics?.[key];
    if (previous === undefined || current === undefined) continue;
    const delta = current - previous;
    if (!delta) continue;
    effects.push({ key, label, delta });
  }
  effects.slice(0, 5).forEach((effect, index) => {
    const node = document.createElement("div");
    node.className = `floating-effect ${isGoodMetricDelta(effect.key, effect.delta) ? "good" : "bad"}`;
    node.textContent = `${effect.delta > 0 ? "+" : ""}${effect.delta} ${effect.label}`;
    node.style.setProperty("--fx-x", `${(index - 2) * 72}px`);
    node.style.setProperty("--fx-delay", `${index * 70}ms`);
    els.avatar.appendChild(node);
  });
  appState.effectTimer = setTimeout(() => {
    document.querySelectorAll(".floating-effect").forEach((node) => node.remove());
  }, 40000);
}

function addCaption(role, text, analysis = null) {
  if (!text && !analysis) return;
  const item = document.createElement("div");
  item.className = `caption-item ${role === "user" ? "user" : ""}`;
  const speaker = role === "user" ? (isEnglish() ? "Me" : "\u6211") : (isEnglish() ? "Interviewer" : "\u9762\u8bd5\u5b98");
  let html = `<strong>${speaker}</strong><p>${escapeHtml(text || "")}</p>`;
  if (analysis) {
    const scores = [
      [isEnglish() ? "Clarity" : "\u6e05\u6670", analysis.clarity],
      [isEnglish() ? "Depth" : "\u6df1\u5ea6", analysis.depth],
      [isEnglish() ? "Relevance" : "\u76f8\u5173", analysis.relevance],
      [isEnglish() ? "Evidence" : "\u8bc1\u636e", analysis.evidence],
    ]
      .filter(([, value]) => value !== undefined)
      .map(([label, value]) => `<span>${label} ${value}</span>`)
      .join("");
    const problems = (analysis.problems || []).slice(0, 2).map(escapeHtml).join("\uff1b");
    const suggestion = analysis.suggested_improvement || problems || "";
    const sample = analysis.sample_answer || analysis.answer_example || analysis.example_answer || "";
    html += `<div class="caption-eval">${scores}<em>${escapeHtml(suggestion)}</em>${sample ? `<p class="caption-sample"><b>${isEnglish() ? "Sample" : "\u6837\u677f"}</b>${escapeHtml(sample)}</p>` : ""}</div>`;
  }
  item.innerHTML = html;
  els.captionLog.appendChild(item);
  els.captionLog.scrollTop = els.captionLog.scrollHeight;
}

function setQuestion(question, state, tts) {
  appState.currentQuestion = question;
  els.questionText.textContent = questionText(question) || (isEnglish() ? "The interview has reached the closing condition." : "\u5df2\u8fbe\u5230\u53ef\u6536\u5c3e\u72b6\u6001\u3002");
  if (state?.question_count !== undefined) {
    els.roundLine.textContent = isEnglish()
      ? `Question ${state.question_count} / ${state.min_questions}-${state.max_questions}`
      : `\u7b2c ${state.question_count} \u95ee / ${state.min_questions}-${state.max_questions} \u95ee`;
  }
  addCaption("interviewer", questionText(question) || "");
  if (tts?.audio_url) playQuestionAudio(tts.audio_url);
  else {
    els.questionAudio.removeAttribute("src");
    if (els.replayQuestionButton) els.replayQuestionButton.disabled = true;
  }
}

function questionText(question) {
  const value = question?.question ?? question?.next_question ?? question?.text ?? question?.content ?? "";
  if (typeof value === "string") return value;
  if (value === null || value === undefined) return "";
  try {
    return JSON.stringify(value);
  } catch {
    return String(value);
  }
}

function playQuestionAudio(url) {
  els.questionAudio.src = url;
  if (els.replayQuestionButton) els.replayQuestionButton.disabled = false;
  if (appState.autoSpeak) els.questionAudio.play().catch((error) => log("audio/play blocked", { message: error.message }));
}

function renderReport(report) {
  els.reportPanel.classList.remove("is-hidden");
  const strengths = (report.strengths || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  const weaknesses = (report.weaknesses || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  const plan = (report.next_practice_plan || []).map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  els.reportBox.innerHTML = `
    <div class="score-card"><strong>${escapeHtml(report.overall_score ?? "--")}</strong><span>${isEnglish() ? "Overall Score" : "\u603b\u4f53\u8bc4\u5206"}</span></div>
    <h3>${isEnglish() ? "Summary" : "\u603b\u7ed3"}</h3><p>${escapeHtml(report.summary || "")}</p>
    <h3>${isEnglish() ? "Strengths" : "\u4f18\u52bf"}</h3><ul>${strengths || `<li>${isEnglish() ? "None yet" : "\u6682\u65e0"}</li>`}</ul>
    <h3>${isEnglish() ? "Issues" : "\u95ee\u9898"}</h3><ul>${weaknesses || `<li>${isEnglish() ? "None yet" : "\u6682\u65e0"}</li>`}</ul>
    <h3>${isEnglish() ? "Next Practice" : "\u4e0b\u4e00\u6b65\u8bad\u7ec3"}</h3><ul>${plan || `<li>${isEnglish() ? "None yet" : "\u6682\u65e0"}</li>`}</ul>`;
}

async function checkHealth() {
  const data = await api("/api/health");
  els.systemLine.textContent = `${data.llm_provider} · ${data.speech_provider} · ${data.tts_provider}`;
  log("health", data);
}

async function parseAndStart() {
  const cachedMaterialId = els.materialCacheSelect.value;
  const file = appState.pendingFile || els.materialFile.files[0];
  if (!file && !cachedMaterialId) return toast(TXT.chooseFile);
  if (file && !cachedMaterialId) {
    const validationError = validateMaterialFile(file);
    if (validationError) return toast(validationError);
  }
  setUploading(true);
  try {
    let material;
    if (cachedMaterialId) {
      material = await api(`/api/material/cache/${cachedMaterialId}`);
      log("material/cache", material);
    } else {
      const params = new URLSearchParams({ filename: file.name, scenario: els.scenarioSelect.value });
      material = await api(`/api/material/upload-bytes?${params.toString()}`, {
        method: "POST",
        headers: { "Content-Type": file.type || "application/octet-stream" },
        body: await file.arrayBuffer(),
      });
      log("material", material);
      await loadMaterialCache();
    }
    appState.profile = material.profile;
    if (!material.profile) {
      throw new Error(isEnglish() ? "No applicant profile was generated after parsing the material" : "\u6750\u6599\u89e3\u6790\u540e\u6ca1\u6709\u751f\u6210\u753b\u50cf");
    }

    appState.autoSpeak = els.autoSpeakInput.checked;
    setCaptionVisibility(els.defaultCaptionsInput.checked);
    setQuestionTextVisibility(els.showQuestionTextInput.checked);
    const start = await api("/api/interview/start", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        profile: material.profile,
        scenario: els.scenarioSelect.value,
        target_hint: els.targetInput.value,
        min_questions: Number(els.minQuestionsInput.value || 8),
        max_questions: Number(els.maxQuestionsInput.value || 10),
        mode: els.modeSelect.value,
        persona: els.personaSelect.value,
        language: appState.language,
        auto_tts: true,
      }),
    });
    appState.sessionId = start.session_id;
    appState.canFinish = start.can_finish;
    els.sessionLine.textContent = start.session_id;
    els.uploadView.classList.add("is-hidden");
    els.interviewView.classList.remove("is-hidden");
    els.captionToggle.disabled = false;
    els.questionTextToggle.disabled = false;
    els.recordButton.disabled = false;
    els.finishButton.disabled = false;
    updateMetrics(start.state);
    setQuestion(start.question, start.state, start.tts);
    log("interview/start", start);
    toast(isEnglish() ? "Interview started" : "\u9762\u8bd5\u5f00\u59cb");
  } catch (error) {
    log("start error", { message: error.message });
    toast(error.message);
  } finally {
    setUploading(false);
  }
}

async function loadMaterialCache() {
  const data = await api("/api/material/cache");
  const materials = data.materials || [];
  els.materialCacheSelect.innerHTML =
    `<option value="">${isEnglish() ? "Do not use cache" : "\u4e0d\u4f7f\u7528\u7f13\u5b58"}</option>` +
    materials
      .map((item) => {
        const label = materialCacheLabel(item);
        return `<option value="${escapeHtml(item.material_id)}" data-file-name="${escapeHtml(item.file_name || "")}" data-scenario="${escapeHtml(item.scenario || "unknown")}">${escapeHtml(label)}</option>`;
      })
      .join("");
  log("material/cache/list", data);
}

function materialCacheLabel(item) {
  const name = item.file_name || item.material_id;
  const scenario = item.scenario || "unknown";
  const scenarioNames = isEnglish()
    ? { job: "Job", academic: "Academic", unknown: "General" }
    : { job: "\u6c42\u804c", academic: "\u5347\u5b66", unknown: "\u901a\u7528" };
  return `${name} · ${scenarioNames[scenario] || scenario}`;
}

function refreshMaterialCacheLabels() {
  if (!els.materialCacheSelect) return;
  const current = els.materialCacheSelect.value;
  [...els.materialCacheSelect.options].forEach((option) => {
    if (!option.value) {
      option.textContent = isEnglish() ? "Do not use cache" : "\u4e0d\u4f7f\u7528\u7f13\u5b58";
      return;
    }
    option.textContent = materialCacheLabel({
      material_id: option.value,
      file_name: option.dataset.fileName || "",
      scenario: option.dataset.scenario || "unknown",
    });
  });
  els.materialCacheSelect.value = current;
}

async function clearMaterialCache() {
  const data = await api("/api/material/cache", { method: "DELETE" });
  clearCacheChoice();
  await loadMaterialCache();
  toast(isEnglish() ? `Cleared ${data.deleted ?? 0} parsed materials` : `\u5df2\u6e05\u9664 ${data.deleted ?? 0} \u6761\u89e3\u6790\u7f13\u5b58`);
}

async function toggleRecording() {
  if (appState.mediaRecorder?.state === "recording") return appState.mediaRecorder.stop();
  if (!appState.sessionId) return;
  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true },
    });
    appState.audioChunks = [];
    const preferred = ["audio/webm;codecs=opus", "audio/webm", "audio/mp4"];
    const mimeType = preferred.find((type) => MediaRecorder.isTypeSupported(type));
    appState.mediaRecorder = mimeType ? new MediaRecorder(stream, { mimeType }) : new MediaRecorder(stream);
    appState.mediaRecorder.ondataavailable = (event) => {
      if (event.data.size > 0) appState.audioChunks.push(event.data);
    };
    appState.mediaRecorder.onstop = async () => {
      appState.audioBlob = new Blob(appState.audioChunks, { type: appState.mediaRecorder.mimeType || "audio/webm" });
      stream.getTracks().forEach((track) => track.stop());
      stopVolumeMeter();
      setRecording(false);
      log("record/blob", {
        type: appState.audioBlob.type,
        size: appState.audioBlob.size,
        seconds: Math.round((Date.now() - appState.recordStartedAt) / 1000),
        chunks: appState.audioChunks.length,
      });
      await submitVoiceAnswer();
    };
    appState.mediaRecorder.start(1000);
    startVolumeMeter(stream);
    setRecording(true);
  } catch (error) {
    stopVolumeMeter();
    log("record error", { message: error.message });
    toast(isEnglish() ? "Microphone is unavailable" : "\u9ea6\u514b\u98ce\u4e0d\u53ef\u7528");
  }
}

async function submitVoiceAnswer() {
  if (!appState.audioBlob || !appState.sessionId) return;
  const recordedSeconds = Math.max(1, Math.round((Date.now() - appState.recordStartedAt) / 1000));
  if (appState.audioBlob.size < Math.min(120000, recordedSeconds * 2500)) {
    toast(TXT.audioTooSmall);
    log("voice-answer skipped", {
      reason: "audio too small",
      size: appState.audioBlob.size,
      seconds: recordedSeconds,
      type: appState.audioBlob.type,
    });
    return;
  }
  els.recordButton.disabled = true;
  els.recordTitle.textContent = TXT.thinking;
  els.recordHint.textContent = TXT.thinkingHint;
  try {
    const ext = appState.audioBlob.type.includes("mp4") ? "m4a" : "webm";
    const params = new URLSearchParams({ filename: `answer.${ext}` });
    const data = await api(`/api/interview/${appState.sessionId}/voice-answer-bytes?${params.toString()}`, {
      method: "POST",
      headers: { "Content-Type": appState.audioBlob.type || "application/octet-stream" },
      body: await appState.audioBlob.arrayBuffer(),
    });
    appState.lastPayload = data;
    appState.canFinish = data.can_finish;
    addCaption("user", data.speech?.text || "", data.analysis);
    showRewards(data.rewards || []);
    showQuip(quipFromAnalysis(data.analysis, data.state), moodFromTurn(data.analysis, data.state));
    updateMetrics(data.state, true);
    if (data.next_question) setQuestion(data.next_question, data.state, data.tts);
    else {
      setQuestion({ question: isEnglish() ? "This interview has reached the closing condition. You can generate the report now." : "\u672c\u8f6e\u9762\u8bd5\u5df2\u8fbe\u5230\u6536\u5c3e\u6761\u4ef6\uff0c\u53ef\u4ee5\u751f\u6210\u62a5\u544a\u3002" }, data.state, null);
      els.finishButton.disabled = false;
    }
    log("voice-answer", data);
  } catch (error) {
    log("voice-answer error", { message: error.message });
    toast(error.message);
  } finally {
    els.recordButton.disabled = false;
    els.recordTitle.textContent = TXT.readyRecord;
    els.recordHint.textContent = TXT.readyHint;
  }
}

async function finishInterview() {
  if (!appState.sessionId) return;
  els.finishButton.disabled = true;
  try {
    const data = await api(`/api/interview/${appState.sessionId}/finish`, { method: "POST" });
    renderReport(data.report);
    log("finish", data);
    toast(isEnglish() ? "Report generated" : "\u62a5\u544a\u5df2\u751f\u6210");
    await loadRecords();
  } catch (error) {
    log("finish error", { message: error.message });
    toast(error.message);
  } finally {
    els.finishButton.disabled = false;
  }
}

async function loadRecords() {
  const data = await api("/api/records");
  els.recordsList.innerHTML = (data.records || [])
    .map((record) => {
      const title = record.target_hint || record.scenario || (isEnglish() ? "Interview Record" : "\u9762\u8bd5\u8bb0\u5f55");
      const status = record.finished ? (isEnglish() ? "Completed" : "\u5df2\u5b8c\u6210") : (isEnglish() ? "In progress" : "\u8fdb\u884c\u4e2d");
      const count = isEnglish() ? `${record.question_count || 0} questions` : `${record.question_count || 0} \u95ee`;
      return `<div class="record-item"><strong>${escapeHtml(title)}</strong><span>${escapeHtml(record.session_id)}</span><span>${count} · ${status}</span></div>`;
    })
    .join("");
  log("records", data);
}

async function clearRecords() {
  const data = await api("/api/records", { method: "DELETE" });
  log("records/clear", data);
  await loadRecords();
  toast(isEnglish() ? "Records cleared" : "\u8bb0\u5f55\u5df2\u6e05\u9664");
}

function resetInterview() {
  stopVolumeMeter();
  appState.profile = null;
  appState.sessionId = null;
  appState.currentQuestion = null;
  appState.currentMetrics = null;
  appState.previousMetrics = null;
  appState.audioBlob = null;
  appState.lastPayload = null;
  appState.pendingFile = null;
  els.materialFile.value = "";
  els.fileName.textContent = isEnglish() ? "Drop or choose a file" : "\u62d6\u62fd\u6216\u9009\u62e9\u6587\u4ef6";
  els.dropZone.classList.remove("has-file");
  els.captionLog.innerHTML = "";
  els.reportPanel.classList.add("is-hidden");
  els.uploadView.classList.remove("is-hidden");
  els.interviewView.classList.add("is-hidden");
  els.captionToggle.disabled = true;
  els.questionTextToggle.disabled = true;
  els.recordButton.disabled = true;
}

function bind() {
  els.languageToggle.addEventListener("click", () => {
    appState.language = isEnglish() ? "zh" : "en";
    applyLanguage();
    toast(isEnglish() ? "English interview mode enabled" : "\u5df2\u5207\u56de\u4e2d\u6587\u9762\u8bd5\u6a21\u5f0f");
  });
  els.settingsToggle.addEventListener("click", () => showPanel("settingsPanel"));
  els.recordsToggle.addEventListener("click", () => {
    showPanel("recordsPanel");
    loadRecords().catch((error) => log("records error", { message: error.message }));
  });
  els.developerToggle.addEventListener("click", () => showPanel("developerPanel"));
  document.querySelectorAll(".close-panel").forEach((button) => button.addEventListener("click", () => closePanel(button.dataset.close)));
  els.captionToggle.addEventListener("click", () => setCaptionVisibility(!appState.captionsVisible));
  els.questionTextToggle.addEventListener("click", () => setQuestionTextVisibility(!appState.questionTextVisible));
  els.autoSpeakInput.addEventListener("change", () => (appState.autoSpeak = els.autoSpeakInput.checked));
  els.showQuestionTextInput.addEventListener("change", () => setQuestionTextVisibility(els.showQuestionTextInput.checked));
  els.modeSelect.addEventListener("change", updateInterviewDescriptions);
  els.personaSelect.addEventListener("change", updateInterviewDescriptions);
  els.replayQuestionButton.addEventListener("click", () => {
    if (!els.questionAudio.src) return;
    els.questionAudio.currentTime = 0;
    els.questionAudio.play().catch((error) => log("audio/replay blocked", { message: error.message }));
  });
  els.dropZone.addEventListener("click", (event) => {
    if (event.target === els.materialFile) return;
    els.materialFile.click();
  });
  els.dropZone.addEventListener("keydown", (event) => {
    if (event.key !== "Enter" && event.key !== " ") return;
    event.preventDefault();
    els.materialFile.click();
  });
  els.refreshMaterialsButton.addEventListener("click", () => loadMaterialCache().catch((error) => toast(error.message)));
  els.clearMaterialsButton.addEventListener("click", () => clearMaterialCache().catch((error) => toast(error.message)));
  els.materialCacheSelect.addEventListener("change", () => {
    if (els.materialCacheSelect.value) {
      clearFileChoice();
      els.fileName.textContent = isEnglish() ? "Parsed cache selected" : "\u5df2\u9009\u62e9\u89e3\u6790\u7f13\u5b58";
      els.dropZone.classList.add("has-file");
    }
  });
  els.materialFile.addEventListener("change", () => {
    const file = els.materialFile.files[0];
    if (!file) return;
    const validationError = validateMaterialFile(file);
    if (validationError) {
      clearFileChoice();
      return toast(validationError);
    }
    clearCacheChoice();
    appState.pendingFile = file;
    setDropComplete(file.name);
  });
  ["dragenter", "dragover", "dragleave", "drop"].forEach((eventName) => {
    document.addEventListener(eventName, (event) => {
      if (!event.dataTransfer?.types?.includes("Files")) return;
      event.preventDefault();
    });
  });
  ["dragenter", "dragover"].forEach((eventName) => {
    els.dropZone.addEventListener(eventName, (event) => {
      event.preventDefault();
      els.dropZone.classList.add("is-dragging");
    });
  });
  ["dragleave", "drop"].forEach((eventName) => {
    els.dropZone.addEventListener(eventName, (event) => {
      event.preventDefault();
      els.dropZone.classList.remove("is-dragging");
    });
  });
  els.dropZone.addEventListener("drop", (event) => {
    const file = event.dataTransfer.files[0];
    if (!file) return;
    const validationError = validateMaterialFile(file);
    if (validationError) return toast(validationError);
    appState.pendingFile = file;
    els.materialFile.value = "";
    clearCacheChoice();
    setDropComplete(file.name);
  });
  els.enterButton.addEventListener("click", parseAndStart);
  els.recordButton.addEventListener("click", toggleRecording);
  els.finishButton.addEventListener("click", finishInterview);
  els.resetButton.addEventListener("click", resetInterview);
  els.clearCaptionButton.addEventListener("click", () => (els.captionLog.innerHTML = ""));
  els.refreshRecordsButton.addEventListener("click", () => loadRecords().catch((error) => toast(error.message)));
  els.clearRecordsButton.addEventListener("click", () => clearRecords().catch((error) => toast(error.message)));
  els.snapshotButton.addEventListener("click", () => log("snapshot", { sessionId: appState.sessionId, metrics: appState.currentMetrics, question: appState.currentQuestion, lastPayload: appState.lastPayload }));
  els.clearLogButton.addEventListener("click", () => (els.developerLog.textContent = ""));
  window.addEventListener("keydown", (event) => {
    if (event.key.toLowerCase() !== "r") return;
    if (["INPUT", "SELECT", "TEXTAREA"].includes(document.activeElement?.tagName)) return;
    if (els.recordButton.disabled) return;
    event.preventDefault();
    toggleRecording();
  });
}

bind();
applyLanguage();
setQuestionTextVisibility(false);
updateInterviewDescriptions();
updateMetrics({ mood: 60, pressure: 35, skepticism: 40, interest: 70, strictness: 55 });
checkHealth().catch((error) => log("health error", { message: error.message }));
loadMaterialCache().catch((error) => log("material/cache error", { message: error.message }));

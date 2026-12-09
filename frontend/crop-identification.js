const MAX_FILE_BYTES = 5 * 1024 * 1024;
const ALLOWED_MIME_TYPES = new Set(["image/jpeg", "image/png"]);
const ALLOWED_EXTENSIONS = [".jpg", ".jpeg", ".png"];

const translations = {
  en: {
    brandTagline: "Smart Cultivation Suite",
    navOverview: "Overview",
    navDashboard: "Dashboard",
    navModules: "Advisory Modules",
    modCropIdTitle: "Crop Identification",
    modDiseaseTitle: "Disease Detection",
    modSoilTitle: "Soil Analysis",
    modCropRecTitle: "Crop Recommendation",
    modIrrigationTitle: "Smart Irrigation",
    modFertilizerTitle: "Fertilizer Recommendation",
    modCalendarTitle: "Crop Growth Calendar",
    modMarketTitle: "Market Analysis",
    modAssistantTitle: "Farmer Assistant",
    sidebarFooterTitle: "Module 1 • Crop Vision",
    sidebarFooterNote: "Structured for TensorFlow CNN / transfer learning integration.",
    topbarSubtitle: "Module 1 — AI Crop Identification",
    backToDashboard: "Back to Dashboard",
    pageEyebrow: "MODULE 1 • AI CROP IDENTIFICATION",
    pageTitle: "Crop Identification",
    pageDescription: "Upload a clear JPG, JPEG, or PNG crop or leaf image to validate media and run AI crop classification when a trained TensorFlow model is available.",
    modelCheckingTitle: "Checking AI model status...",
    modelCheckingDetail: "Connecting to /api/crop-identification/status",
    modelUnavailableTitle: "AI Crop Identification Not Yet Available",
    modelUnavailableDetail: "No trained TensorFlow classification model is installed yet. Image upload and backend validation are active; predictions will activate once a trained model is added.",
    modelReadyTitle: "AI Crop Model Ready",
    modelReadyDetail: "Trained TensorFlow model is loaded and ready for inference.",
    modelStatusErrorTitle: "Unable to verify model status",
    modelStatusErrorDetail: "Could not reach /api/crop-identification/status. Make sure Flask is running.",
    uploadHeading: "1. Upload Crop Image",
    dropTitle: "Click to select an image or drag and drop",
    dropHint: "Supported formats: JPG, JPEG, PNG up to 5 MB",
    clearImageBtn: "Remove",
    identifyBtn: "Identify Crop",
    identifyingBtn: "Analyzing...",
    resultHeading: "2. Identification Result",
    resultBadgeAwaiting: "Awaiting Image",
    resultBadgeReady: "Image Ready",
    resultBadgeUnavailable: "Model Not Available",
    resultBadgePredicted: "Identified",
    resultBadgeUnknown: "Unknown / Unsupported",
    resultBadgeError: "Validation Error",
    unknownCropValue: "Unknown / Unsupported Image",
    unknownCropInfo: "This image could not be reliably matched to a supported vegetable class.",
    predictedCropLabel: "Predicted Crop",
    confidenceLabel: "Confidence Score",
    cropInfoLabel: "Crop Information",
    soilPreferenceLabel: "Preferred Soil Profile",
    growthDurationLabel: "Approximate Growth Duration",
    cultivationSeasonLabel: "Cultivation Season",
    harvestingPeriodLabel: "Harvesting Period",
    detailAwaitingModel: "Available once a trained model identifies a crop.",
    detailPending: "--",
    openCropAdvisoryBtn: "Open Rule-Based Cultivation & Irrigation Advisory",
    manualFallbackTitle: "Manual Crop Selection Fallback",
    manualFallbackDesc: "Choose a crop manually below to view verified soil, season, irrigation, fertilizer, and pest/disease reference advisory.",
    selectCropPlaceholder: "-- Select a crop --",
    openManualAdvisoryBtn: "Open Manual Advisory",
    errInvalidType: "Unsupported file format. Please select a JPG, JPEG, or PNG image.",
    errEmptyFile: "The selected file is empty. Please choose a valid image.",
    errTooLarge: "File size exceeds the 5 MB limit. Please upload a smaller image.",
    errSelectFirst: "Please upload a valid JPG, JPEG, or PNG image first.",
    errNetwork: "Could not reach the Flask backend. Verify the server is running.",
    unavailableValue: "Unavailable (No trained model)",
    unavailableConfidence: "N/A",
    alertUnavailablePrefix: "Uploaded image validated successfully",
    alertUnavailableSuffix: "AI identification is not yet available because no trained TensorFlow model exists. No demo or placeholder prediction was generated."
  },
  ta: {
    brandTagline: "ஸ்மார்ட் வேளாண்மை தளம்",
    navOverview: "கண்ணோட்டம்",
    navDashboard: "டாஷ்போர்டு",
    navModules: "ஆலோசனை தொகுதிகள்",
    modCropIdTitle: "பயிர் அடையாளம்",
    modDiseaseTitle: "நோய் கண்டறிதல்",
    modSoilTitle: "மண் பகுப்பாய்வு",
    modCropRecTitle: "பயிர் பரிந்துரை",
    modIrrigationTitle: "ஸ்மார்ட் நீர்ப்பாசனம்",
    modFertilizerTitle: "உரப் பரிந்துரை",
    modCalendarTitle: "பயிர் வளர்ச்சி நாட்காட்டி",
    modMarketTitle: "சந்தை பகுப்பாய்வு",
    modAssistantTitle: "விவசாயி உதவியாளர்",
    sidebarFooterTitle: "தொகுதி 1 • பயிர் பார்வை",
    sidebarFooterNote: "TensorFlow CNN / transfer learning இணைப்பிற்காக தயார் செய்யப்பட்டுள்ளது.",
    topbarSubtitle: "தொகுதி 1 — AI பயிர் அடையாளம்",
    backToDashboard: "டாஷ்போர்டுக்குத் திரும்பு",
    pageEyebrow: "தொகுதி 1 • AI பயிர் அடையாளம்",
    pageTitle: "பயிர் அடையாளம்",
    pageDescription: "தெளிவான JPG, JPEG அல்லது PNG பயிர்/இலைப் படத்தைப் பதிவேற்றி சரிபார்க்கவும். பயிற்சி பெற்ற TensorFlow மாதிரி சேர்க்கப்பட்டவுடன் AI கணிப்பு செயல்படும்.",
    modelCheckingTitle: "AI மாதிரி நிலை சரிபார்க்கப்படுகிறது...",
    modelCheckingDetail: "/api/crop-identification/status உடன் இணைகிறது",
    modelUnavailableTitle: "AI பயிர் அடையாளம் இன்னும் கிடைக்கவில்லை",
    modelUnavailableDetail: "பயிற்சி பெற்ற TensorFlow வகைப்பாடு மாதிரி இன்னும் நிறுவப்படவில்லை. படப் பதிவேற்றமும் பின்தள சரிபார்ப்பும் செயலில் உள்ளன; மாதிரி சேர்க்கப்பட்டதும் கணிப்பு தொடங்கும்.",
    modelReadyTitle: "AI பயிர் மாதிரி தயாராக உள்ளது",
    modelReadyDetail: "பயிற்சி பெற்ற TensorFlow மாதிரி ஏற்றப்பட்டு கணிப்பிற்குத் தயாராக உள்ளது.",
    modelStatusErrorTitle: "மாதிரி நிலையைச் சரிபார்க்க முடியவில்லை",
    modelStatusErrorDetail: "/api/crop-identification/status இணைக்க முடியவில்லை. Flask இயங்குவதை உறுதிசெய்க.",
    uploadHeading: "1. பயிர் படத்தைப் பதிவேற்றவும்",
    dropTitle: "படத்தைத் தேர்ந்தெடுக்க கிளிக் செய்யவும் அல்லது இங்கே இழுத்து விடவும்",
    dropHint: "ஆதரிக்கப்படும் வடிவங்கள்: JPG, JPEG, PNG (அதிகபட்சம் 5 MB)",
    clearImageBtn: "நீக்கு",
    identifyBtn: "பயிரை அடையாளம் காண்",
    identifyingBtn: "பகுப்பாய்வு செய்கிறது...",
    resultHeading: "2. அடையாள முடிவு",
    resultBadgeAwaiting: "படம் காத்திருக்கிறது",
    resultBadgeReady: "படம் தயார்",
    resultBadgeUnavailable: "மாதிரி இல்லை",
    resultBadgePredicted: "அடையாளம் காணப்பட்டது",
    resultBadgeUnknown: "அறியப்படாத / ஆதரவற்ற படம்",
    resultBadgeError: "சரிபார்ப்பு பிழை",
    unknownCropValue: "அறியப்படாத / ஆதரவற்ற படம்",
    unknownCropInfo: "ஆதரிக்கப்படும் காய்கறி வகைகளுடன் இந்தப் படத்தை நம்பகமாகப் பொருத்த முடியவில்லை.",
    predictedCropLabel: "கணிக்கப்பட்ட பயிர்",
    confidenceLabel: "நம்பகத்தன்மை அளவு",
    cropInfoLabel: "பயிர் விவரம்",
    soilPreferenceLabel: "பரிந்துரைக்கப்பட்ட மண் தன்மை",
    growthDurationLabel: "தோராய வளர்ச்சி காலம்",
    cultivationSeasonLabel: "சாகுபடி பருவம்",
    harvestingPeriodLabel: "அறுவடை காலம்",
    detailAwaitingModel: "பயிற்சி பெற்ற மாதிரி பயிரை அடையாளம் கண்டவுடன் இங்கே காண்பிக்கப்படும்.",
    detailPending: "--",
    openCropAdvisoryBtn: "பயிருக்கான விதி-அடிப்படை சாகுபடி & நீர்ப்பாசன ஆலோசனையைத் திற",
    manualFallbackTitle: "கையால் பயிர் தேர்வு (மாற்று வழி)",
    manualFallbackDesc: "படம் தெளிவாக இல்லையெனில் கீழே உள்ள பட்டியலில் இருந்து பயிரைத் தேர்ந்தெடுத்து சாகுபடி & ஆலோசனையைப் பார்க்கவும்.",
    selectCropPlaceholder: "-- பயிரைத் தேர்ந்தெடுக்கவும் --",
    openManualAdvisoryBtn: "தேர்ந்தெடுத்த பயிர் ஆலோசனையைத் திற",
    errInvalidType: "ஆதரிக்கப்படாத கோப்பு வகை. JPG, JPEG அல்லது PNG படத்தைத் தேர்ந்தெடுக்கவும்.",
    errEmptyFile: "தேர்ந்தெடுக்கப்பட்ட கோப்பு காலியாக உள்ளது. சரியான படத்தைத் தேர்ந்தெடுக்கவும்.",
    errTooLarge: "கோப்பு அளவு 5 MB வரம்பை விட அதிகமாக உள்ளது.",
    errSelectFirst: "முதலில் சரியான JPG, JPEG அல்லது PNG படத்தைப் பதிவேற்றவும்.",
    errNetwork: "Flask பின்தளத்தைத் தொடர்பு கொள்ள முடியவில்லை. சேவையகம் இயங்குவதை உறுதிசெய்க.",
    unavailableValue: "கிடைக்கவில்லை (மாதிரி இல்லை)",
    unavailableConfidence: "இல்லை",
    alertUnavailablePrefix: "பதிவேற்றப்பட்ட படம் வெற்றிகரமாக சரிபார்க்கப்பட்டது",
    alertUnavailableSuffix: "பயிற்சி பெற்ற TensorFlow மாதிரி இல்லாததால் AI கணிப்பு இன்னும் கிடைக்கவில்லை. போலியான கணிப்பு எதுவும் காட்டப்படவில்லை."
  }
};

let currentLang = "en";
let selectedFile = null;
let previewObjectUrl = null;
let modelStatusState = "checking"; // checking | ready | unavailable | error
let modelFileLabel = "";
let modelUnavailableReason = "";
let lastResultState = null; // null | "unavailable" | "predicted" | "error"
let lastResponsePayload = null;
let lastErrorMessage = "";

const sidebar = document.querySelector("#sidebar");
const sidebarBackdrop = document.querySelector("#sidebarBackdrop");
const openSidebarBtn = document.querySelector("#openSidebarBtn");
const closeSidebarBtn = document.querySelector("#closeSidebarBtn");
const langButtons = document.querySelectorAll(".lang-btn");

const modelStatusBanner = document.querySelector("#modelStatusBanner");
const modelStatusTitle = document.querySelector("#modelStatusTitle");
const modelStatusDetail = document.querySelector("#modelStatusDetail");

const cropUploadForm = document.querySelector("#cropUploadForm");
const dropZone = document.querySelector("#dropZone");
const cropImageInput = document.querySelector("#cropImageInput");
const uploadError = document.querySelector("#uploadError");
const previewCard = document.querySelector("#previewCard");
const imagePreview = document.querySelector("#imagePreview");
const previewFileName = document.querySelector("#previewFileName");
const previewFileStats = document.querySelector("#previewFileStats");
const clearImageBtn = document.querySelector("#clearImageBtn");
const identifyBtn = document.querySelector("#identifyBtn");

const resultStateBadge = document.querySelector("#resultStateBadge");
const resultAlert = document.querySelector("#resultAlert");
const predictedCropValue = document.querySelector("#predictedCropValue");
const confidenceValue = document.querySelector("#confidenceValue");
const confidenceFill = document.querySelector("#confidenceFill");
const cropInfoValue = document.querySelector("#cropInfoValue");
const soilPreferenceValue = document.querySelector("#soilPreferenceValue");
const growthDurationValue = document.querySelector("#growthDurationValue");
const cultivationSeasonValue = document.querySelector("#cultivationSeasonValue");
const harvestingPeriodValue = document.querySelector("#harvestingPeriodValue");
const advisoryCtaWrap = document.querySelector("#advisoryCtaWrap");
const openAdvisoryLink = document.querySelector("#openAdvisoryLink");
const manualFallbackWrap = document.querySelector("#manualFallbackWrap");
const manualFallbackCrop = document.querySelector("#manualFallbackCrop");
const openManualAdvisoryBtn = document.querySelector("#openManualAdvisoryBtn");

function formatBytes(bytes) {
  if (bytes < 1024) {
    return `${bytes} B`;
  }
  if (bytes < 1024 * 1024) {
    return `${(bytes / 1024).toFixed(1)} KB`;
  }
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
}

function setSidebarOpen(isOpen) {
  sidebar.classList.toggle("is-open", isOpen);
  sidebarBackdrop.hidden = !isOpen;
  sidebarBackdrop.classList.toggle("is-visible", isOpen);
  openSidebarBtn.setAttribute("aria-expanded", String(isOpen));
}

function showUploadError(message) {
  if (!message) {
    uploadError.hidden = true;
    uploadError.textContent = "";
    return;
  }
  uploadError.textContent = message;
  uploadError.hidden = false;
}

function resetResultPanel() {
  const t = translations[currentLang];
  lastResultState = null;
  lastResponsePayload = null;
  lastErrorMessage = "";

  resultStateBadge.className = "status-badge";
  resultStateBadge.textContent = selectedFile ? t.resultBadgeReady : t.resultBadgeAwaiting;

  resultAlert.hidden = true;
  resultAlert.className = "result-alert";
  resultAlert.textContent = "";

  predictedCropValue.textContent = t.detailPending;
  confidenceValue.textContent = t.detailPending;
  confidenceFill.style.width = "0%";

  cropInfoValue.textContent = t.detailAwaitingModel;
  soilPreferenceValue.textContent = t.detailPending;
  growthDurationValue.textContent = t.detailPending;
  cultivationSeasonValue.textContent = t.detailPending;
  harvestingPeriodValue.textContent = t.detailPending;
  advisoryCtaWrap.hidden = true;
  manualFallbackWrap.hidden = true;
}

function renderModelBanner() {
  const t = translations[currentLang];
  modelStatusBanner.classList.remove("is-loading", "is-ready", "is-unavailable", "is-error");

  if (modelStatusState === "ready") {
    modelStatusBanner.classList.add("is-ready");
    modelStatusTitle.textContent = t.modelReadyTitle;
    modelStatusDetail.textContent = modelFileLabel
      ? `${t.modelReadyDetail} (${modelFileLabel})`
      : t.modelReadyDetail;
    return;
  }

  if (modelStatusState === "unavailable") {
    modelStatusBanner.classList.add("is-unavailable");
    modelStatusTitle.textContent = t.modelUnavailableTitle;
    modelStatusDetail.textContent = modelUnavailableReason
      ? `${t.modelUnavailableDetail} (${modelUnavailableReason})`
      : t.modelUnavailableDetail;
    return;
  }

  if (modelStatusState === "error") {
    modelStatusBanner.classList.add("is-error");
    modelStatusTitle.textContent = t.modelStatusErrorTitle;
    modelStatusDetail.textContent = t.modelStatusErrorDetail;
    return;
  }

  modelStatusBanner.classList.add("is-loading");
  modelStatusTitle.textContent = t.modelCheckingTitle;
  modelStatusDetail.textContent = t.modelCheckingDetail;
}

function renderResults() {
  const t = translations[currentLang];
  if (!lastResultState) {
    resetResultPanel();
    return;
  }

  if (lastResultState === "unavailable" && lastResponsePayload) {
    const fileInfo = lastResponsePayload.uploaded_file;
    const fileSummary = fileInfo
      ? `${fileInfo.filename} (${fileInfo.format}, ${formatBytes(fileInfo.size_bytes)})`
      : "";

    resultStateBadge.className = "status-badge is-warning";
    resultStateBadge.textContent = t.resultBadgeUnavailable;

    resultAlert.hidden = false;
    resultAlert.className = "result-alert is-warning";
    resultAlert.textContent = fileSummary
      ? `${t.alertUnavailablePrefix}: ${fileSummary}. ${t.alertUnavailableSuffix}`
      : t.alertUnavailableSuffix;

    predictedCropValue.textContent = t.unavailableValue;
    confidenceValue.textContent = t.unavailableConfidence;
    confidenceFill.style.width = "0%";

    cropInfoValue.textContent = t.detailAwaitingModel;
    soilPreferenceValue.textContent = t.detailPending;
    growthDurationValue.textContent = t.detailPending;
    cultivationSeasonValue.textContent = t.detailPending;
    harvestingPeriodValue.textContent = t.detailPending;
    advisoryCtaWrap.hidden = true;
    manualFallbackWrap.hidden = false;
    return;
  }

  if (lastResultState === "unknown" && lastResponsePayload) {
    const confidence = Number(lastResponsePayload.confidence ?? 0);
    resultStateBadge.className = "status-badge is-warning";
    resultStateBadge.textContent = t.resultBadgeUnknown;

    resultAlert.hidden = false;
    resultAlert.className = "result-alert is-warning";
    resultAlert.textContent = lastResponsePayload.message || t.unknownCropInfo;

    predictedCropValue.textContent = lastResponsePayload.predicted_crop || t.unknownCropValue;
    confidenceValue.textContent = `${confidence.toFixed(2)}%`;
    confidenceFill.style.width = `${Math.max(0, Math.min(100, confidence))}%`;

    cropInfoValue.textContent = t.unknownCropInfo;
    soilPreferenceValue.textContent = t.detailPending;
    growthDurationValue.textContent = t.detailPending;
    cultivationSeasonValue.textContent = t.detailPending;
    harvestingPeriodValue.textContent = t.detailPending;
    advisoryCtaWrap.hidden = true;
    manualFallbackWrap.hidden = false;
    return;
  }

  if (lastResultState === "predicted" && lastResponsePayload) {
    const info = lastResponsePayload.crop_info || {};
    const confidence = Number(lastResponsePayload.confidence ?? 0);

    resultStateBadge.className = "status-badge is-success";
    resultStateBadge.textContent = t.resultBadgePredicted;

    resultAlert.hidden = true;
    predictedCropValue.textContent = lastResponsePayload.predicted_crop || t.detailPending;
    confidenceValue.textContent = `${confidence.toFixed(2)}%`;
    confidenceFill.style.width = `${Math.max(0, Math.min(100, confidence))}%`;

    cropInfoValue.textContent = info.crop_information || t.detailPending;
    soilPreferenceValue.textContent = info.soil_preference || t.detailPending;
    growthDurationValue.textContent = info.growth_duration || t.detailPending;
    cultivationSeasonValue.textContent = info.cultivation_season || t.detailPending;
    harvestingPeriodValue.textContent = info.harvesting_period || t.detailPending;
    const rawCrop = (lastResponsePayload.raw_label || "").trim().toLowerCase();
    openAdvisoryLink.href = rawCrop
      ? `/?crop=${encodeURIComponent(rawCrop)}&source=ai_identified&confidence=${encodeURIComponent(confidence.toFixed(2))}#advisory-section`
      : "/#advisory-section";
    advisoryCtaWrap.hidden = !rawCrop;
    manualFallbackWrap.hidden = true;
    return;
  }

  if (lastResultState === "error") {
    resultStateBadge.className = "status-badge is-error";
    resultStateBadge.textContent = t.resultBadgeError;

    resultAlert.hidden = false;
    resultAlert.className = "result-alert is-error";
    resultAlert.textContent = lastErrorMessage || t.errNetwork;
    advisoryCtaWrap.hidden = true;
    manualFallbackWrap.hidden = false;
  }
}

function applyLanguage(lang) {
  currentLang = lang;
  const t = translations[lang];
  document.documentElement.lang = lang;

  document.querySelectorAll("[data-i18n]").forEach((element) => {
    const key = element.dataset.i18n;
    if (typeof t[key] === "string") {
      element.textContent = t[key];
    }
  });

  langButtons.forEach((button) => {
    const isActive = button.dataset.lang === lang;
    button.classList.toggle("is-active", isActive);
    button.setAttribute("aria-pressed", String(isActive));
  });

  renderModelBanner();
  renderResults();
}

function clearSelectedFile() {
  selectedFile = null;
  cropImageInput.value = "";
  identifyBtn.disabled = true;
  previewCard.hidden = true;
  imagePreview.removeAttribute("src");
  previewFileName.textContent = "";
  previewFileStats.textContent = "";
  if (previewObjectUrl) {
    URL.revokeObjectURL(previewObjectUrl);
    previewObjectUrl = null;
  }
  showUploadError("");
  resetResultPanel();
}

function validateAndPreviewFile(file) {
  const t = translations[currentLang];
  showUploadError("");

  if (!file) {
    return;
  }

  const lowerName = file.name.toLowerCase();
  const hasAllowedExtension = ALLOWED_EXTENSIONS.some((ext) => lowerName.endsWith(ext));
  const hasAllowedMime = !file.type || ALLOWED_MIME_TYPES.has(file.type.toLowerCase());

  if (!hasAllowedExtension || !hasAllowedMime) {
    clearSelectedFile();
    showUploadError(t.errInvalidType);
    return;
  }

  if (file.size === 0) {
    clearSelectedFile();
    showUploadError(t.errEmptyFile);
    return;
  }

  if (file.size > MAX_FILE_BYTES) {
    clearSelectedFile();
    showUploadError(t.errTooLarge);
    return;
  }

  if (previewObjectUrl) {
    URL.revokeObjectURL(previewObjectUrl);
  }

  selectedFile = file;
  previewObjectUrl = URL.createObjectURL(file);
  imagePreview.src = previewObjectUrl;
  previewFileName.textContent = file.name;
  previewFileStats.textContent = `${formatBytes(file.size)}`;
  previewCard.hidden = false;
  identifyBtn.disabled = false;

  imagePreview.onload = () => {
    previewFileStats.textContent = `${formatBytes(file.size)} • ${imagePreview.naturalWidth} × ${imagePreview.naturalHeight} px`;
  };

  resetResultPanel();
}

async function fetchModelStatus() {
  modelStatusState = "checking";
  renderModelBanner();

  try {
    const response = await fetch("/api/crop-identification/status");
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    const data = await response.json();
    if (data.model_available) {
      modelStatusState = "ready";
      modelFileLabel = data.model_file || "";
      modelUnavailableReason = "";
    } else {
      modelStatusState = "unavailable";
      modelFileLabel = "";
      modelUnavailableReason = data.reason || "";
    }
  } catch {
    modelStatusState = "error";
  }

  renderModelBanner();
}

cropImageInput.addEventListener("change", (event) => {
  const file = event.target.files?.[0];
  validateAndPreviewFile(file);
});

dropZone.addEventListener("dragover", (event) => {
  event.preventDefault();
  dropZone.classList.add("is-dragover");
});

dropZone.addEventListener("dragleave", () => {
  dropZone.classList.remove("is-dragover");
});

dropZone.addEventListener("drop", (event) => {
  event.preventDefault();
  dropZone.classList.remove("is-dragover");
  const file = event.dataTransfer?.files?.[0];
  validateAndPreviewFile(file);
});

clearImageBtn.addEventListener("click", clearSelectedFile);

cropUploadForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const t = translations[currentLang];

  if (!selectedFile) {
    showUploadError(t.errSelectFirst);
    return;
  }

  showUploadError("");
  identifyBtn.disabled = true;
  identifyBtn.textContent = t.identifyingBtn;

  try {
    const formData = new FormData();
    formData.append("image", selectedFile);

    const response = await fetch("/api/crop-identification", {
      method: "POST",
      body: formData
    });

    const data = await response.json();

    if (response.ok && data.model_available && data.status === "unknown") {
      lastResultState = "unknown";
      lastResponsePayload = data;
    } else if (response.ok && data.model_available) {
      lastResultState = "predicted";
      lastResponsePayload = data;
    } else if (response.status === 503 || data.model_available === false) {
      lastResultState = "unavailable";
      lastResponsePayload = data;
    } else {
      lastResultState = "error";
      lastErrorMessage = data.error || t.errNetwork;
    }
  } catch {
    lastResultState = "error";
    lastErrorMessage = t.errNetwork;
  } finally {
    identifyBtn.disabled = !selectedFile;
    identifyBtn.textContent = translations[currentLang].identifyBtn;
    renderResults();
  }
});

langButtons.forEach((button) => {
  button.addEventListener("click", () => {
    const chosenLang = button.dataset.lang;
    if (chosenLang && chosenLang !== currentLang) {
      applyLanguage(chosenLang);
    }
  });
});

openSidebarBtn.addEventListener("click", () => setSidebarOpen(true));
closeSidebarBtn.addEventListener("click", () => setSidebarOpen(false));
sidebarBackdrop.addEventListener("click", () => setSidebarOpen(false));

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && sidebar.classList.contains("is-open")) {
    setSidebarOpen(false);
  }
});

async function loadManualFallbackCrops() {
  if (!manualFallbackCrop) {
    return;
  }
  try {
    const response = await fetch("/api/advisory/options");
    if (!response.ok) {
      return;
    }
    const data = await response.json();
    const crops = Array.isArray(data.crops) ? data.crops : [];
    const placeholder = manualFallbackCrop.querySelector('option[value=""]');
    manualFallbackCrop.innerHTML = "";
    if (placeholder) {
      manualFallbackCrop.appendChild(placeholder);
    }
    for (const crop of crops) {
      const opt = document.createElement("option");
      opt.value = crop.id;
      opt.textContent = crop.label;
      manualFallbackCrop.appendChild(opt);
    }
  } catch {
    // Keep placeholder if options fail
  }
}

if (manualFallbackCrop && openManualAdvisoryBtn) {
  manualFallbackCrop.addEventListener("change", () => {
    openManualAdvisoryBtn.disabled = !manualFallbackCrop.value;
  });
  openManualAdvisoryBtn.addEventListener("click", () => {
    if (!manualFallbackCrop.value) {
      return;
    }
    window.location.href = `/?crop=${encodeURIComponent(manualFallbackCrop.value)}&source=manual#advisory-section`;
  });
}

applyLanguage("en");
fetchModelStatus();
loadManualFallbackCrops();

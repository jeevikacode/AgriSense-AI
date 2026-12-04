const translations = {
  en: {
    brandTagline: "Smart Cultivation Suite",
    navOverview: "Overview",
    navDashboard: "Dashboard",
    navModules: "Advisory Modules",
    sidebarFooterTitle: "Flask API Workspace",
    sidebarFooterNote: "Core dashboard ready. Modules will be activated incrementally.",
    topbarSubtitle: "Crop Intelligence & Smart Cultivation Advisory",
    healthPillIdle: "Backend: Not checked",
    healthPillChecking: "Backend: Checking...",
    healthPillConnected: "Backend: Connected",
    healthPillError: "Backend: Unreachable",
    heroEyebrow: "SMART AGRICULTURE • AI ADVISORY PLATFORM",
    heroTitle: "Welcome to AgriSense AI",
    heroDescription: "Manage crop identification, soil insights, irrigation planning, and cultivation workflows from one unified dashboard.",
    backendCardTitle: "Backend Connection",
    checkBackendBtn: "Check Backend Connection",
    statusInitial: "Not checked yet.",
    statusChecking: "Checking...",
    statusError: "Could not reach the backend. Make sure Flask is running.",
    summaryHeading: "Platform Summary",
    sumModulesLabel: "Advisory Modules",
    sumModulesMeta: "Planned in roadmap",
    sumBackendLabel: "Flask Backend Status",
    sumBackendIdle: "Pending Check",
    sumBackendChecking: "Checking...",
    sumBackendConnected: "Connected",
    sumBackendError: "Offline",
    sumBackendMetaIdle: "Run health check above",
    sumBackendMetaConnected: "/api/health responded ok",
    sumBackendMetaError: "Unable to reach Flask API",
    sumLanguageLabel: "Active Language",
    sumLanguageName: "English",
    sumLanguageMeta: "English / தமிழ் supported",
    sumDataLabel: "Advisory Mode",
    sumDataValue: "Rule-Based Ready",
    sumDataMeta: "Select a crop below",
    modulesHeading: "Agriculture Modules",
    modulesSubtitle: "Explore upcoming tools. Each module will be integrated step by step without placeholder predictions.",
    comingSoon: "Coming Soon",
    moduleActiveBadge: "Module 1 Ready",
    ruleBasedBadge: "Rule-Based Ready",
    openModuleLabel: "Open Module",
    openAdvisoryBtn: "Open Advisory",
    moduleActionLabel: "View Status",
    modCropIdTitle: "Crop Identification",
    modCropIdDesc: "Identify crop species and varieties from leaf or plant imagery.",
    modDiseaseTitle: "Disease Detection",
    modDiseaseDesc: "Detect early signs of plant diseases and leaf stress for timely action.",
    modSoilTitle: "Soil Analysis",
    modSoilDesc: "Evaluate soil nutrients, pH balance, and organic health indicators.",
    modCropRecTitle: "Crop Recommendation",
    modCropRecDesc: "Recommend suitable crops based on soil profile and regional climate.",
    modIrrigationTitle: "Smart Irrigation",
    modIrrigationDesc: "Plan water schedules efficiently using crop stage and moisture needs.",
    modFertilizerTitle: "Fertilizer Recommendation",
    modFertilizerDesc: "Provide balanced NPK and micronutrient guidance for healthy growth.",
    modCalendarTitle: "Crop Growth Calendar",
    modCalendarDesc: "Track sowing, vegetative, flowering, and harvest milestones.",
    modMarketTitle: "Market Analysis",
    modMarketDesc: "Review verified market trends and mandi pricing once integrated.",
    modAssistantTitle: "Farmer Assistant",
    modAssistantDesc: "Interactive bilingual advisory support in English and Tamil.",
    activityHeading: "Recent Activity",
    activitySubtitle: "Live session events recorded in this browser.",
    clearActivityBtn: "Clear Log",
    activityEmpty: "No session events recorded yet.",
    logDashboardReady: "Dashboard initialized and ready.",
    logBackendOk: "Verified Flask backend connection (/api/health: ok).",
    logBackendFail: "Backend health check failed. Ensure Flask server is running.",
    logLanguageChanged: "Switched interface language to English.",
    logModuleSelected: (name) => `Selected "${name}" module (Coming Soon).`,
    moduleNoticeText: (name) => `${name} — Coming Soon. This module will be implemented in an upcoming step.`,
    advisoryHeading: "Cultivation, Irrigation & Fertilizer Advisory",
    ruleBasedLabel: "Rule-Based Guidance (Non-AI)",
    advisorySubtitle: "Select a crop, growth stage, soil type, and weather condition to view deterministic agronomic rules.",
    ruleDisclaimerTitle: "Rule-Based Advisory Notice:",
    ruleDisclaimerBody: "These guidelines come from predefined agronomic rules based on your inputs — they are not AI model predictions or soil-lab prescriptions.",
    labelCrop: "Select Crop",
    labelStage: "Growth Stage",
    labelSoil: "Soil Type",
    labelMoisture: "Weather / Moisture Condition",
    advisorySubmitBtn: "Get Rule-Based Advisory",
    advisoryLoadingBtn: "Loading Rules...",
    ruleBasedResultTag: "Rule-Based Output • Not AI Prediction",
    advCropLabel: "Selected Crop",
    advSeasonLabel: "Suitable Season",
    advDurationLabel: "Growth Duration",
    advHarvestLabel: "Harvesting Period",
    advSoilPrefLabel: "Recommended Soil Profile",
    advCultivationHeading: "Cultivation Steps",
    advIrrigationHeading: "Irrigation Guidance (Rule-Based)",
    advCropStageLbl: "Crop & Stage Rule:",
    advStageRuleLbl: "Stage Principle:",
    advSoilAdjLbl: "Soil Adjustment:",
    advClimateAdjLbl: "Weather Adjustment:",
    advFertilizerHeading: "Fertilizer Guidance (General Rule-Based)",
    advFertStageLbl: "Stage Nutrient Focus:",
    advFertCropLbl: "General Crop Guideline:",
    advFertSoilLbl: "Soil Nutrient Rule:",
    advFertCautionLbl: "Soil-Test Precaution:",
    advisoryFetchError: "Could not load rule-based advisory from Flask backend.",
    sumDataActiveMeta: (crop) => `Rule-based guidance: ${crop}`,
    logAdvisoryLoaded: (crop) => `Generated rule-based cultivation, irrigation & fertilizer advisory for ${crop}.`
  },
  ta: {
    brandTagline: "ஸ்மார்ட் வேளாண்மை தளம்",
    navOverview: "கண்ணோட்டம்",
    navDashboard: "டாஷ்போர்டு",
    navModules: "ஆலோசனை தொகுதிகள்",
    sidebarFooterTitle: "Flask API பணியிடம்",
    sidebarFooterNote: "முதன்மை டாஷ்போர்டு தயார். தொகுதிகள் படிப்படியாக சேர்க்கப்படும்.",
    topbarSubtitle: "பயிர் நுண்ணறிவு மற்றும் ஸ்மார்ட் சாகுபடி ஆலோசனை",
    healthPillIdle: "பின்தளம்: சரிபார்க்கப்படவில்லை",
    healthPillChecking: "பின்தளம்: சரிபார்க்கிறது...",
    healthPillConnected: "பின்தளம்: இணைக்கப்பட்டது",
    healthPillError: "பின்தளம்: இணைப்பு இல்லை",
    heroEyebrow: "ஸ்மார்ட் வேளாண்மை • AI ஆலோசனை தளம்",
    heroTitle: "AgriSense AI-க்கு வரவேற்கிறோம்",
    heroDescription: "பயிர் அடையாளம், மண் பகுப்பாய்வு, நீர்ப்பாசன திட்டமிடல் மற்றும் சாகுபடி வழிகாட்டலை ஒரே இடத்தில் நிர்வகிக்கவும்.",
    backendCardTitle: "பின்தள இணைப்பு",
    checkBackendBtn: "பின்தள இணைப்பைச் சரிபார்",
    statusInitial: "இன்னும் சரிபார்க்கப்படவில்லை.",
    statusChecking: "சரிபார்க்கிறது...",
    statusError: "பின்தளத்தைத் தொடர்பு கொள்ள முடியவில்லை. Flask இயங்குவதை உறுதிசெய்க.",
    summaryHeading: "தள சுருக்கம்",
    sumModulesLabel: "ஆலோசனை தொகுதிகள்",
    sumModulesMeta: "திட்டமிடப்பட்டவை",
    sumBackendLabel: "Flask பின்தள நிலை",
    sumBackendIdle: "சரிபார்ப்பு தேவை",
    sumBackendChecking: "சரிபார்க்கிறது...",
    sumBackendConnected: "இணைக்கப்பட்டது",
    sumBackendError: "இணைப்பு இல்லை",
    sumBackendMetaIdle: "மேலே உள்ள சரிபார்ப்பை இயக்கவும்",
    sumBackendMetaConnected: "/api/health பதில்: ok",
    sumBackendMetaError: "Flask API-ஐ அணுக முடியவில்லை",
    sumLanguageLabel: "செயலில் உள்ள மொழி",
    sumLanguageName: "தமிழ்",
    sumLanguageMeta: "English / தமிழ் ஆதரவு",
    sumDataLabel: "ஆலோசனை முறை",
    sumDataValue: "விதி-அடிப்படை தயார்",
    sumDataMeta: "கீழே பயிரைத் தேர்ந்தெடுக்கவும்",
    modulesHeading: "வேளாண்மை தொகுதிகள்",
    modulesSubtitle: "வரவிருக்கும் கருவிகளைப் பார்க்கவும். ஒவ்வொரு தொகுதியும் உண்மையான தரவுடன் படிப்படியாக சேர்க்கப்படும்.",
    comingSoon: "விரைவில்",
    moduleActiveBadge: "தொகுதி 1 தயார்",
    ruleBasedBadge: "விதி-அடிப்படை தயார்",
    openModuleLabel: "தொகுதியைத் திற",
    openAdvisoryBtn: "ஆலோசனையைத் திற",
    moduleActionLabel: "நிலையைப் பார்",
    modCropIdTitle: "பயிர் அடையாளம்",
    modCropIdDesc: "இலை அல்லது தாவரப் படங்களிலிருந்து பயிர் வகைகளை அடையாளம் காணுங்கள்.",
    modDiseaseTitle: "நோய் கண்டறிதல்",
    modDiseaseDesc: "பயிர் நோய்கள் மற்றும் இலை பாதிப்புகளை ஆரம்பத்திலேயே கண்டறியுங்கள்.",
    modSoilTitle: "மண் பகுப்பாய்வு",
    modSoilDesc: "மண் சத்துக்கள், pH அளவு மற்றும் மண் ஆரோக்கியத்தை மதிப்பிடுங்கள்.",
    modCropRecTitle: "பயிர் பரிந்துரை",
    modCropRecDesc: "மண் தன்மை மற்றும் காலநிலைக்கு ஏற்ப சிறந்த பயிர்களைத் தேர்ந்தெடுங்கள்.",
    modIrrigationTitle: "ஸ்மார்ட் நீர்ப்பாசனம்",
    modIrrigationDesc: "பயிர் வளர்ச்சி நிலை மற்றும் ஈரப்பதத்திற்கு ஏற்ப நீர் பாய்ச்சலைத் திட்டமிடுங்கள்.",
    modFertilizerTitle: "உரப் பரிந்துரை",
    modFertilizerDesc: "ஆரோக்கியமான வளர்ச்சிக்கு சமச்சீர் NPK மற்றும் நுண்ணூட்ட வழிகாட்டல்.",
    modCalendarTitle: "பயிர் வளர்ச்சி நாட்காட்டி",
    modCalendarDesc: "விதைப்பு, வளர்ச்சி, பூத்தல் மற்றும் அறுவடை நிலைகளைக் கண்காணிக்கவும்.",
    modMarketTitle: "சந்தை பகுப்பாய்வு",
    modMarketDesc: "ஒருங்கிணைக்கப்பட்ட பிறகு நம்பகமான சந்தை நிலவரம் மற்றும் விலை விவரங்கள்.",
    modAssistantTitle: "விவசாயி உதவியாளர்",
    modAssistantDesc: "தமிழ் மற்றும் ஆங்கிலத்தில் இருமொழி வேளாண் ஆலோசனை உதவி.",
    activityHeading: "சமீபத்திய செயல்பாடுகள்",
    activitySubtitle: "இந்த உலாவியில் பதிவு செய்யப்பட்ட நேரடி நிகழ்வுகள்.",
    clearActivityBtn: "பதிவை அழி",
    activityEmpty: "இன்னும் செயல்பாடுகள் எதுவும் பதிவு செய்யப்படவில்லை.",
    logDashboardReady: "டாஷ்போர்டு தொடங்கப்பட்டு தயாராக உள்ளது.",
    logBackendOk: "Flask பின்தள இணைப்பு உறுதிசெய்யப்பட்டது (/api/health: ok).",
    logBackendFail: "பின்தள இணைப்பு சரிபார்ப்பு தோல்வியடைந்தது.",
    logLanguageChanged: "இடைமுக மொழி தமிழாக மாற்றப்பட்டது.",
    logModuleSelected: (name) => `"${name}" தொகுதி தேர்ந்தெடுக்கப்பட்டது (விரைவில்).`,
    moduleNoticeText: (name) => `${name} — விரைவில். இந்த தொகுதி அடுத்த கட்டத்தில் உருவாக்கப்படும்.`,
    advisoryHeading: "சாகுபடி, நீர்ப்பாசனம் & உர ஆலோசனை",
    ruleBasedLabel: "விதி-அடிப்படை வழிகாட்டல் (AI அல்ல)",
    advisorySubtitle: "பயிர், வளர்ச்சி நிலை, மண் வகை மற்றும் வானிலையைத் தேர்ந்தெடுத்து விதி-அடிப்படை வேளாண் வழிகாட்டலைப் பெறுங்கள்.",
    ruleDisclaimerTitle: "விதி-அடிப்படை ஆலோசனை குறிப்பு:",
    ruleDisclaimerBody: "இந்தப் பரிந்துரைகள் உங்கள் உள்ளீடுகளின் அடிப்படையில் முன்வரையறுக்கப்பட்ட வேளாண் விதிகளிலிருந்து பெறப்படுகின்றன — இவை AI கணிப்புகள் அல்லது மண் பரிசோதனை அறிக்கைகள் அல்ல.",
    labelCrop: "பயிரைத் தேர்ந்தெடுக்கவும்",
    labelStage: "வளர்ச்சி நிலை",
    labelSoil: "மண் வகை",
    labelMoisture: "வானிலை / ஈரப்பத நிலை",
    advisorySubmitBtn: "விதி-அடிப்படை ஆலோசனையைப் பெறுக",
    advisoryLoadingBtn: "விதிகள் ஏற்றப்படுகின்றன...",
    ruleBasedResultTag: "விதி-அடிப்படை முடிவு • AI கணிப்பு அல்ல",
    advCropLabel: "தேர்ந்தெடுக்கப்பட்ட பயிர்",
    advSeasonLabel: "ஏற்ற சாகுபடி பருவம்",
    advDurationLabel: "வளர்ச்சி காலம்",
    advHarvestLabel: "அறுவடை காலம்",
    advSoilPrefLabel: "பரிந்துரைக்கப்பட்ட மண் தன்மை",
    advCultivationHeading: "சாகுபடி படிகள்",
    advIrrigationHeading: "நீர்ப்பாசன வழிகாட்டல் (விதி-அடிப்படை)",
    advCropStageLbl: "பயிர் & நிலை விதி:",
    advStageRuleLbl: "வளர்ச்சி நிலை விதி:",
    advSoilAdjLbl: "மண் சரிசெய்தல்:",
    advClimateAdjLbl: "வானிலை சரிசெய்தல்:",
    advFertilizerHeading: "உர வழிகாட்டல் (பொது விதி-அடிப்படை)",
    advFertStageLbl: "நிலை ஊட்டச்சத்து கவனம்:",
    advFertCropLbl: "பொது பயிர் வழிகாட்டி:",
    advFertSoilLbl: "மண் ஊட்டச்சத்து விதி:",
    advFertCautionLbl: "மண் பரிசோதனை எச்சரிக்கை:",
    advisoryFetchError: "Flask பின்தளத்திலிருந்து விதி-அடிப்படை ஆலோசனையை ஏற்ற முடியவில்லை.",
    sumDataActiveMeta: (crop) => `விதி-அடிப்படை வழிகாட்டல்: ${crop}`,
    logAdvisoryLoaded: (crop) => `${crop} பயிருக்கான விதி-அடிப்படை சாகுபடி, நீர்ப்பாசனம் & உர ஆலோசனை பெறப்பட்டது.`
  }
};

const moduleTitleKeys = {
  "crop-identification": "modCropIdTitle",
  "disease-detection": "modDiseaseTitle",
  "soil-analysis": "modSoilTitle",
  "crop-recommendation": "modCropRecTitle",
  "smart-irrigation": "modIrrigationTitle",
  "fertilizer-recommendation": "modFertilizerTitle",
  "crop-growth-calendar": "modCalendarTitle",
  "market-analysis": "modMarketTitle",
  "farmer-assistant": "modAssistantTitle"
};

let currentLang = "en";
let backendState = "idle"; // idle | checking | connected | error
let lastBackendStatusValue = "";
let selectedModuleId = null;

const activityEntries = [];

const sidebar = document.querySelector("#sidebar");
const sidebarBackdrop = document.querySelector("#sidebarBackdrop");
const openSidebarBtn = document.querySelector("#openSidebarBtn");
const closeSidebarBtn = document.querySelector("#closeSidebarBtn");
const statusButton = document.querySelector("#statusButton");
const statusText = document.querySelector("#status");
const headerHealthPill = document.querySelector("#headerHealthPill");
const headerHealthText = document.querySelector("#headerHealthText");
const summaryBackendValue = document.querySelector("#summaryBackendValue");
const summaryBackendMeta = document.querySelector("#summaryBackendMeta");
const summaryLanguageValue = document.querySelector("#summaryLanguageValue");
const moduleNotice = document.querySelector("#moduleNotice");
const activityList = document.querySelector("#activityList");
const clearActivityBtn = document.querySelector("#clearActivityBtn");
const langButtons = document.querySelectorAll(".lang-btn");
const moduleCards = document.querySelectorAll(".module-card");
const navLinks = document.querySelectorAll(".nav-link");
const summaryAdvisoryMeta = document.querySelector("#summaryAdvisoryMeta");

const advisoryForm = document.querySelector("#advisoryForm");
const advisoryCropSelect = document.querySelector("#advisoryCrop");
const advisoryStageSelect = document.querySelector("#advisoryStage");
const advisorySoilSelect = document.querySelector("#advisorySoil");
const advisoryMoistureSelect = document.querySelector("#advisoryMoisture");
const advisorySubmitBtn = document.querySelector("#advisorySubmitBtn");
const advisoryError = document.querySelector("#advisoryError");
const advisoryResults = document.querySelector("#advisoryResults");
const appliedRulesList = document.querySelector("#appliedRulesList");
const advCropName = document.querySelector("#advCropName");
const advSeasonValue = document.querySelector("#advSeasonValue");
const advDurationValue = document.querySelector("#advDurationValue");
const advHarvestValue = document.querySelector("#advHarvestValue");
const advSoilPrefValue = document.querySelector("#advSoilPrefValue");
const cultivationStepsList = document.querySelector("#cultivationStepsList");
const advIrrCropStage = document.querySelector("#advIrrCropStage");
const advIrrGeneral = document.querySelector("#advIrrGeneral");
const advIrrSoil = document.querySelector("#advIrrSoil");
const advIrrClimate = document.querySelector("#advIrrClimate");
const advFertStage = document.querySelector("#advFertStage");
const advFertCrop = document.querySelector("#advFertCrop");
const advFertSoil = document.querySelector("#advFertSoil");
const advFertCaution = document.querySelector("#advFertCaution");

let lastAdvisoryPayload = null;

function formatTime(date) {
  return date.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
}

function getModuleTitle(moduleId, lang = currentLang) {
  const key = moduleTitleKeys[moduleId];
  return key ? translations[lang][key] : moduleId;
}

function renderActivityLog() {
  const t = translations[currentLang];
  activityList.innerHTML = "";

  if (activityEntries.length === 0) {
    const emptyItem = document.createElement("li");
    emptyItem.className = "activity-empty";
    emptyItem.textContent = t.activityEmpty;
    activityList.appendChild(emptyItem);
    return;
  }

  for (const entry of activityEntries) {
    const item = document.createElement("li");
    item.className = "activity-item";

    const main = document.createElement("div");
    main.className = "activity-main";

    const dot = document.createElement("span");
    dot.className = entry.type === "error" ? "activity-dot is-error" : "activity-dot";
    dot.setAttribute("aria-hidden", "true");

    const text = document.createElement("p");
    text.className = "activity-text";
    text.textContent = entry.getMessage(currentLang);

    main.append(dot, text);

    const time = document.createElement("span");
    time.className = "activity-time";
    time.textContent = entry.time;

    item.append(main, time);
    activityList.appendChild(item);
  }
}

function addActivity(getMessage, type = "info") {
  activityEntries.unshift({
    getMessage,
    type,
    time: formatTime(new Date())
  });

  if (activityEntries.length > 8) {
    activityEntries.pop();
  }

  renderActivityLog();
}

function updateBackendUI() {
  const t = translations[currentLang];

  headerHealthPill.classList.remove("is-idle", "is-connected", "is-error");
  statusText.classList.remove("is-connected", "is-error");

  if (backendState === "checking") {
    headerHealthPill.classList.add("is-idle");
    headerHealthText.textContent = t.healthPillChecking;
    statusText.textContent = t.statusChecking;
    summaryBackendValue.textContent = t.sumBackendChecking;
    summaryBackendMeta.textContent = t.sumBackendMetaIdle;
    return;
  }

  if (backendState === "connected") {
    headerHealthPill.classList.add("is-connected");
    statusText.classList.add("is-connected");
    headerHealthText.textContent = t.healthPillConnected;
    statusText.textContent = currentLang === "ta"
      ? `பின்தளம் இணைக்கப்பட்டது: ${lastBackendStatusValue}`
      : `Backend connected: ${lastBackendStatusValue}`;
    summaryBackendValue.textContent = t.sumBackendConnected;
    summaryBackendMeta.textContent = t.sumBackendMetaConnected;
    return;
  }

  if (backendState === "error") {
    headerHealthPill.classList.add("is-error");
    statusText.classList.add("is-error");
    headerHealthText.textContent = t.healthPillError;
    statusText.textContent = t.statusError;
    summaryBackendValue.textContent = t.sumBackendError;
    summaryBackendMeta.textContent = t.sumBackendMetaError;
    return;
  }

  headerHealthPill.classList.add("is-idle");
  headerHealthText.textContent = t.healthPillIdle;
  statusText.textContent = t.statusInitial;
  summaryBackendValue.textContent = t.sumBackendIdle;
  summaryBackendMeta.textContent = t.sumBackendMetaIdle;
}

function updateModuleNotice() {
  if (!selectedModuleId) {
    moduleNotice.hidden = true;
    moduleNotice.textContent = "";
    return;
  }

  const title = getModuleTitle(selectedModuleId);
  moduleNotice.textContent = translations[currentLang].moduleNoticeText(title);
  moduleNotice.hidden = false;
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

  summaryLanguageValue.textContent = t.sumLanguageName;

  langButtons.forEach((button) => {
    const isActive = button.dataset.lang === lang;
    button.classList.toggle("is-active", isActive);
    button.setAttribute("aria-pressed", String(isActive));
  });

  updateBackendUI();
  updateModuleNotice();
  renderActivityLog();
  if (lastAdvisoryPayload && summaryAdvisoryMeta) {
    summaryAdvisoryMeta.textContent = t.sumDataActiveMeta(lastAdvisoryPayload.crop_overview.display_name);
  }
}

function setSidebarOpen(isOpen) {
  sidebar.classList.toggle("is-open", isOpen);
  sidebarBackdrop.hidden = !isOpen;
  sidebarBackdrop.classList.toggle("is-visible", isOpen);
  openSidebarBtn.setAttribute("aria-expanded", String(isOpen));
}

function selectModule(moduleId, shouldScroll = false) {
  selectedModuleId = moduleId;

  moduleCards.forEach((card) => {
    const isMatch = card.dataset.module === moduleId;
    card.classList.toggle("is-selected", isMatch);
    if (isMatch && shouldScroll) {
      card.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  });

  navLinks.forEach((link) => {
    const isMatch = link.dataset.moduleTarget === moduleId;
    link.classList.toggle("is-active", isMatch);
  });

  updateModuleNotice();
  addActivity((lang) => translations[lang].logModuleSelected(getModuleTitle(moduleId, lang)));
}

statusButton.addEventListener("click", async () => {
  backendState = "checking";
  statusButton.disabled = true;
  updateBackendUI();

  try {
    const response = await fetch("/api/health");
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    const data = await response.json();
    lastBackendStatusValue = data.status || "ok";
    backendState = "connected";
    updateBackendUI();
    addActivity((lang) => translations[lang].logBackendOk);
  } catch {
    backendState = "error";
    updateBackendUI();
    addActivity((lang) => translations[lang].logBackendFail, "error");
  } finally {
    statusButton.disabled = false;
  }
});

langButtons.forEach((button) => {
  button.addEventListener("click", () => {
    const chosenLang = button.dataset.lang;
    if (chosenLang && chosenLang !== currentLang) {
      applyLanguage(chosenLang);
      addActivity((lang) => translations[lang].logLanguageChanged);
    }
  });
});

moduleCards.forEach((card) => {
  card.addEventListener("click", (event) => {
    if (card.dataset.href) {
      if (!event.target.closest("a")) {
        window.location.href = card.dataset.href;
      }
      return;
    }
    selectModule(card.dataset.module);
  });

  card.addEventListener("keydown", (event) => {
    if (event.key === "Enter" || event.key === " ") {
      if (card.dataset.href) {
        if (!event.target.closest("a")) {
          event.preventDefault();
          window.location.href = card.dataset.href;
        }
        return;
      }
      event.preventDefault();
      selectModule(card.dataset.module);
    }
  });
});

navLinks.forEach((link) => {
  link.addEventListener("click", () => {
    const targetModule = link.dataset.moduleTarget;
    if (targetModule) {
      selectModule(targetModule, true);
    } else {
      selectedModuleId = null;
      moduleCards.forEach((card) => card.classList.remove("is-selected"));
      navLinks.forEach((item) => item.classList.toggle("is-active", item === link));
      updateModuleNotice();
    }

    if (window.innerWidth <= 960) {
      setSidebarOpen(false);
    }
  });
});

function populateSelectOptions(selectEl, items) {
  if (!selectEl || !Array.isArray(items) || items.length === 0) {
    return;
  }
  const previousValue = selectEl.value;
  selectEl.innerHTML = "";
  for (const item of items) {
    const option = document.createElement("option");
    option.value = item.id;
    option.textContent = item.label;
    selectEl.appendChild(option);
  }
  if (items.some((item) => item.id === previousValue)) {
    selectEl.value = previousValue;
  }
}

function renderAdvisoryResult(data) {
  lastAdvisoryPayload = data;
  advisoryError.hidden = true;
  advisoryResults.hidden = false;

  const overview = data.crop_overview || {};
  const irrigation = data.irrigation_guidance || {};
  const fertilizer = data.fertilizer_guidance || {};

  advCropName.textContent = overview.display_name || "--";
  advSeasonValue.textContent = overview.suitable_season || "--";
  advDurationValue.textContent = overview.growth_duration || "--";
  advHarvestValue.textContent = overview.harvesting_period || "--";
  advSoilPrefValue.textContent = overview.soil_preference || "--";

  cultivationStepsList.innerHTML = "";
  for (const step of data.cultivation_steps || []) {
    const li = document.createElement("li");
    li.textContent = step;
    cultivationStepsList.appendChild(li);
  }

  appliedRulesList.innerHTML = "";
  for (const rule of data.applied_rules || []) {
    const chip = document.createElement("span");
    chip.className = "applied-rule-chip";
    chip.textContent = rule;
    appliedRulesList.appendChild(chip);
  }

  advIrrCropStage.textContent = irrigation.crop_stage_guidance || "--";
  advIrrGeneral.textContent = irrigation.general_stage_rule || "--";
  advIrrSoil.textContent = irrigation.soil_adjustment || "--";
  advIrrClimate.textContent = irrigation.climate_adjustment || "--";

  advFertStage.textContent = fertilizer.stage_focus || "--";
  advFertCrop.textContent = fertilizer.general_crop_guideline || "--";
  advFertSoil.textContent = fertilizer.soil_adjustment || "--";
  advFertCaution.textContent = fertilizer.precaution || "--";

  if (summaryAdvisoryMeta && overview.display_name) {
    summaryAdvisoryMeta.textContent = translations[currentLang].sumDataActiveMeta(overview.display_name);
  }
}

async function fetchAdvisory(shouldLog = true) {
  const t = translations[currentLang];
  advisoryError.hidden = true;
  advisorySubmitBtn.disabled = true;
  advisorySubmitBtn.textContent = t.advisoryLoadingBtn;

  try {
    const response = await fetch("/api/advisory", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        crop: advisoryCropSelect.value,
        growth_stage: advisoryStageSelect.value,
        soil_type: advisorySoilSelect.value,
        moisture_condition: advisoryMoistureSelect.value
      })
    });
    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.error || `HTTP ${response.status}`);
    }
    renderAdvisoryResult(data);
    if (shouldLog) {
      const cropLabel = data.crop_overview?.display_name || advisoryCropSelect.value;
      addActivity((lang) => translations[lang].logAdvisoryLoaded(cropLabel));
    }
  } catch (err) {
    advisoryError.textContent = err.message || translations[currentLang].advisoryFetchError;
    advisoryError.hidden = false;
  } finally {
    advisorySubmitBtn.disabled = false;
    advisorySubmitBtn.textContent = translations[currentLang].advisorySubmitBtn;
  }
}

async function initAdvisorySection() {
  try {
    const response = await fetch("/api/advisory/options");
    if (response.ok) {
      const options = await response.json();
      populateSelectOptions(advisoryCropSelect, options.crops);
      populateSelectOptions(advisoryStageSelect, options.growth_stages);
      populateSelectOptions(advisorySoilSelect, options.soil_types);
      populateSelectOptions(advisoryMoistureSelect, options.moisture_conditions);
    }
  } catch {
    // Keep static HTML fallback options if options fetch fails.
  }

  const params = new URLSearchParams(window.location.search);
  const requestedCrop = (params.get("crop") || "").trim().toLowerCase();
  if (requestedCrop && [...advisoryCropSelect.options].some((opt) => opt.value === requestedCrop)) {
    advisoryCropSelect.value = requestedCrop;
  }

  await fetchAdvisory(Boolean(requestedCrop));
}

if (advisoryForm) {
  advisoryForm.addEventListener("submit", (event) => {
    event.preventDefault();
    fetchAdvisory(true);
  });
}

clearActivityBtn.addEventListener("click", () => {
  activityEntries.length = 0;
  renderActivityLog();
});

openSidebarBtn.addEventListener("click", () => setSidebarOpen(true));
closeSidebarBtn.addEventListener("click", () => setSidebarOpen(false));
sidebarBackdrop.addEventListener("click", () => setSidebarOpen(false));

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && sidebar.classList.contains("is-open")) {
    setSidebarOpen(false);
  }
});

applyLanguage("en");
addActivity((lang) => translations[lang].logDashboardReady);
initAdvisorySection();

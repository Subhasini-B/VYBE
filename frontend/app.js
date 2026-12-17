
/* =====================================================
   VYBE - UHV AI COMPANION
   Complete Frontend JavaScript
===================================================== */

const API = "http://127.0.0.1:8000";

/* =====================================================
   DOM ELEMENTS
===================================================== */

const chat = document.getElementById("chat");
const composer = document.getElementById("composer");
const questionInput = document.getElementById("question");
const sendButton = document.getElementById("send");

const languageSelect = document.getElementById("language");
const statusElement = document.getElementById("status");

const themeButton = document.getElementById("theme");
const voiceButton = document.getElementById("voice");
const voiceInputButton = document.getElementById("voiceInput");

/* Onboarding */

const onboarding = document.getElementById("onboarding");

const step1 = document.getElementById("step1");
const step2 = document.getElementById("step2");
const step3 = document.getElementById("step3");

const stepProgress = document.getElementById("stepProgress");
const stepLabel = document.getElementById("stepLabel");

const onboardingName = document.getElementById("onboardingName");
const buddyNameInput = document.getElementById("buddyName");
const onboardingLanguage = document.getElementById("onboardingLanguage");

const step1Next = document.getElementById("step1Next");
const step2Next = document.getElementById("step2Next");
const step2Back = document.getElementById("step2Back");
const step3Back = document.getElementById("step3Back");

const finishOnboarding = document.getElementById("finishOnboarding");
const skipOnboarding = document.getElementById("skipOnboarding");

const avatarChoices = document.getElementById("avatarChoices");
const styleChoices = document.getElementById("styleChoices");

/* Optional document upload elements */

const fileInput = document.getElementById("fileInput");
const uploadButton = document.getElementById("uploadButton");
const reindexButton = document.getElementById("reindexButton");

/* =====================================================
   APP STATE
===================================================== */

let currentLanguage = localStorage.getItem("vybe-language") || "English";

let userName = localStorage.getItem("vybe-name") || "Friend";
let buddyName = localStorage.getItem("vybe-buddy") || "Vee";

let selectedAvatar = localStorage.getItem("vybe-avatar") || "🪔";
let talkingStyle = localStorage.getItem("vybe-style") || "Friendly";

let messages = [];

let isLoading = false;
let voiceEnabled = false;
let isListening = false;

let languageChangeId = 0;

const languageCodes = {
    English: "en-US",
    Tamil: "ta-IN",
    Tanglish: "en-IN",
    Hindi: "hi-IN"
};

/* =====================================================
   TRANSLATIONS
===================================================== */

const translations = {

    English: {
        welcome: "Understand yourself.",
        subtitle: "Explore human values, thoughts, feelings, relationships and harmony.",
        placeholder: "Ask something about UHV...",
        checking: "Checking local AI connection...",
        online: "VYBE is ready!",
        offline: "AI connection unavailable.",
        thinking: "Thinking...",
        error: "Something went wrong. Please try again.",
        greeting: "Hello",
        footer: "Your messages are processed locally using Ollama.",
        listening: "Listening... Speak now.",
        microphoneError: "Could not access microphone.",
        voiceUnsupported: "Voice input is not supported in this browser.",
        uploadSuccess: "Document uploaded successfully.",
        reindexSuccess: "Knowledge base updated successfully."
    },

    Tamil: {
        welcome: "உங்களைப் புரிந்துகொள்ளுங்கள்.",
        subtitle: "மனித மதிப்புகள், எண்ணங்கள், உணர்வுகள் மற்றும் உறவுகளை ஆராயுங்கள்.",
        placeholder: "UHV பற்றி கேளுங்கள்...",
        checking: "AI இணைப்பைச் சரிபார்க்கிறது...",
        online: "VYBE தயாராக உள்ளது!",
        offline: "AI இணைப்பு கிடைக்கவில்லை.",
        thinking: "யோசிக்கிறது...",
        error: "ஏதோ தவறு ஏற்பட்டது. மீண்டும் முயற்சிக்கவும்.",
        greeting: "வணக்கம்",
        footer: "உங்கள் செய்திகள் Ollama மூலம் உள்ளூரிலேயே செயலாக்கப்படுகின்றன.",
        listening: "கேட்டுக்கொண்டிருக்கிறேன்... பேசுங்கள்.",
        microphoneError: "மைக்ரோஃபோனை அணுக முடியவில்லை.",
        voiceUnsupported: "இந்த browser-ல் voice input ஆதரிக்கப்படவில்லை.",
        uploadSuccess: "ஆவணம் வெற்றிகரமாக பதிவேற்றப்பட்டது.",
        reindexSuccess: "Knowledge base புதுப்பிக்கப்பட்டது."
    },

    Tanglish: {
        welcome: "Unnai purinjukko.",
        subtitle: "Human values, thoughts, feelings and relationships pathi explore pannunga.",
        placeholder: "UHV pathi kelunga...",
        checking: "AI connection check pannuthu...",
        online: "VYBE ready ah irukku!",
        offline: "AI connection available illa.",
        thinking: "Yosichitu irukken...",
        error: "Edho problem. Marubadiyum try pannunga.",
        greeting: "Vanakkam",
        footer: "Unga messages Ollama moolama local ah process aagum.",
        listening: "Listening... Ippo pesunga.",
        microphoneError: "Microphone access panna mudiyala.",
        voiceUnsupported: "Indha browser-la voice input support illa.",
        uploadSuccess: "Document successfully upload aagiduchu.",
        reindexSuccess: "Knowledge base update aagiduchu."
    },

    Hindi: {
        welcome: "स्वयं को समझें।",
        subtitle: "मानवीय मूल्यों, विचारों, भावनाओं और संबंधों को समझें।",
        placeholder: "UHV के बारे में पूछें...",
        checking: "AI कनेक्शन जाँचा जा रहा है...",
        online: "VYBE तैयार है!",
        offline: "AI कनेक्शन उपलब्ध नहीं है।",
        thinking: "सोच रहा हूँ...",
        error: "कुछ गलत हुआ। कृपया पुनः प्रयास करें।",
        greeting: "नमस्ते",
        footer: "आपके संदेश Ollama के माध्यम से स्थानीय रूप से संसाधित होते हैं।",
        listening: "सुन रहा हूँ... बोलिए।",
        microphoneError: "माइक्रोफ़ोन उपलब्ध नहीं है।",
        voiceUnsupported: "इस browser में voice input उपलब्ध नहीं है।",
        uploadSuccess: "दस्तावेज़ सफलतापूर्वक अपलोड हुआ।",
        reindexSuccess: "Knowledge base अपडेट हो गया।"
    }

};

function getText(key) {

    return (translations[currentLanguage] || translations.English)[key]
        || translations.English[key]
        || key;

}

/* =====================================================
   STORAGE
===================================================== */

function savePreferences() {

    localStorage.setItem("vybe-name", userName);
    localStorage.setItem("vybe-buddy", buddyName);
    localStorage.setItem("vybe-avatar", selectedAvatar);
    localStorage.setItem("vybe-style", talkingStyle);
    localStorage.setItem("vybe-language", currentLanguage);

}

function loadPreferences() {

    userName = localStorage.getItem("vybe-name") || "Friend";
    buddyName = localStorage.getItem("vybe-buddy") || "Vee";

    selectedAvatar = localStorage.getItem("vybe-avatar") || "🪔";
    talkingStyle = localStorage.getItem("vybe-style") || "Friendly";

    currentLanguage = localStorage.getItem("vybe-language") || "English";

    if (!translations[currentLanguage]) {
        currentLanguage = "English";
    }

    if (languageSelect) {
        languageSelect.value = currentLanguage;
    }

}

/* =====================================================
   ONBOARDING NAVIGATION
===================================================== */

function showStep(number) {

    [step1, step2, step3].forEach((step, index) => {

        if (step) {
            step.hidden = index !== number - 1;
        }

    });

    if (stepLabel) {
        stepLabel.textContent = `STEP ${number} OF 3`;
    }

    if (stepProgress) {

        const dots = stepProgress.querySelectorAll(".step-dot");

        dots.forEach((dot, index) => {

            dot.classList.toggle("active", index < number);
            dot.classList.toggle("completed", index < number - 1);

        });

    }

}

function openOnboarding() {

    if (onboarding) {
        onboarding.classList.remove("hidden");
    }

    showStep(1);

}

function closeOnboarding() {

    if (onboarding) {
        onboarding.classList.add("hidden");
    }

}

/* STEP 1 */

if (step1Next) {

    step1Next.addEventListener("click", () => {

        showStep(2);

        if (onboardingName) {
            onboardingName.focus();
        }

    });

}

/* STEP 2 BACK */

if (step2Back) {

    step2Back.addEventListener("click", () => {
        showStep(1);
    });

}

/* STEP 2 NEXT */

if (step2Next) {

    step2Next.addEventListener("click", () => {

        const name = onboardingName
            ? onboardingName.value.trim()
            : "";

        if (!name) {

            if (onboardingName) {

                onboardingName.classList.add("input-error");
                onboardingName.focus();

            }

            return;

        }

        onboardingName.classList.remove("input-error");

        userName = name;

        buddyName = buddyNameInput
            ? buddyNameInput.value.trim() || "Vee"
            : "Vee";

        updateOnboardingPreview();

        showStep(3);

    });

}

/* REMOVE NAME ERROR WHILE TYPING */

if (onboardingName) {

    onboardingName.addEventListener("input", () => {

        onboardingName.classList.remove("input-error");

    });

}

/* STEP 3 BACK */

if (step3Back) {

    step3Back.addEventListener("click", () => {
        showStep(2);
    });

}

/* =====================================================
   AVATAR SELECTION
===================================================== */

if (avatarChoices) {

    avatarChoices.addEventListener("click", (event) => {

        const button = event.target.closest("[data-avatar]");

        if (!button) return;

        selectedAvatar = button.dataset.avatar;

        avatarChoices.querySelectorAll("[data-avatar]").forEach(option => {

            option.classList.toggle("selected", option === button);

        });

        updateOnboardingPreview();

    });

}

/* =====================================================
   TALKING STYLE SELECTION
===================================================== */

if (styleChoices) {

    styleChoices.addEventListener("click", (event) => {

        const button = event.target.closest("[data-style]");

        if (!button) return;

        talkingStyle = button.dataset.style;

        styleChoices.querySelectorAll("[data-style]").forEach(option => {

            option.classList.toggle("selected", option === button);

        });

        updateOnboardingPreview();

    });

}

/* =====================================================
   ONBOARDING LIVE PREVIEW
===================================================== */

function updateOnboardingPreview() {

    const previewAvatar = document.querySelector(".preview-avatar");
    const previewTitle = document.querySelector(".welcome-preview strong");
    const previewText = document.querySelector(".welcome-preview p");

    if (previewAvatar) {
        previewAvatar.textContent = selectedAvatar;
    }

    if (previewTitle) {
        previewTitle.textContent =
            `${buddyName || "Vee"} is ready to meet you!`;
    }

    if (previewText) {
        previewText.textContent =
            `Your ${talkingStyle.toLowerCase()} learning companion.`;
    }

}

if (buddyNameInput) {

    buddyNameInput.addEventListener("input", () => {

        buddyName = buddyNameInput.value.trim() || "Vee";

        updateOnboardingPreview();

    });

}

/* =====================================================
   FINISH ONBOARDING
===================================================== */

function getGreeting() {

    return getText("greeting");

}

function finishSetup(isGuest = false) {

    if (isGuest) {

        userName = "Friend";
        buddyName = "Vee";
        selectedAvatar = "🪔";
        talkingStyle = "Friendly";

    } else {

        userName = onboardingName
            ? onboardingName.value.trim() || "Friend"
            : "Friend";

        buddyName = buddyNameInput
            ? buddyNameInput.value.trim() || "Vee"
            : "Vee";

        currentLanguage = onboardingLanguage
            ? onboardingLanguage.value || "English"
            : "English";

    }

    savePreferences();

    if (languageSelect) {
        languageSelect.value = currentLanguage;
    }

    if (onboardingLanguage) {
        onboardingLanguage.value = currentLanguage;
    }

    /* Restore selected avatar */

    if (avatarChoices) {

        avatarChoices.querySelectorAll("[data-avatar]").forEach(button => {

            button.classList.toggle(
                "selected",
                button.dataset.avatar === selectedAvatar
            );

        });

    }

    /* Restore talking style */

    if (styleChoices) {

        styleChoices.querySelectorAll("[data-style]").forEach(button => {

            button.classList.toggle(
                "selected",
                button.dataset.style === talkingStyle
            );

        });

    }

    localStorage.setItem("vybe-onboarding-complete", "true");

    closeOnboarding();

    updateInterface();

    if (chat) {
        chat.innerHTML = "";
    }

    messages = [];

    addMessage(
        `${getGreeting()}, ${userName}! 👋 I'm ${buddyName}, your learning buddy. Ask me anything about Universal Human Values.`,
        "bot"
    );

}

if (finishOnboarding) {

    finishOnboarding.addEventListener("click", () => {

        finishSetup(false);

    });

}

if (skipOnboarding) {

    skipOnboarding.addEventListener("click", () => {

        finishSetup(true);

    });

}

/* =====================================================
   INTERFACE LANGUAGE
===================================================== */

function updateInterface() {

    const t = translations[currentLanguage] || translations.English;

    if (questionInput) {
        questionInput.placeholder = t.placeholder;
    }

    const footer = document.querySelector(".footer-note");

    if (footer) {
        footer.textContent = t.footer;
    }

    const welcomeTitle = document.querySelector(".welcome h2");

    if (welcomeTitle) {

        welcomeTitle.innerHTML =
            `${t.welcome}<br><em>Live in harmony.</em>`;

    }

    const welcomeSubtitle = document.querySelector(".welcome > div > p");

    if (welcomeSubtitle) {
        welcomeSubtitle.textContent = t.subtitle;
    }

    document.documentElement.lang =
        languageCodes[currentLanguage] || "en-US";

}

/* MAIN LANGUAGE CHANGE */

if (languageSelect) {

    languageSelect.addEventListener("change", async () => {

        currentLanguage = languageSelect.value;

        savePreferences();

        if (onboardingLanguage) {
            onboardingLanguage.value = currentLanguage;
        }

        updateInterface();

        await translateExistingMessages();

    });

}

/* ONBOARDING LANGUAGE CHANGE */

if (onboardingLanguage) {

    onboardingLanguage.addEventListener("change", () => {

        currentLanguage = onboardingLanguage.value;

        if (languageSelect) {
            languageSelect.value = currentLanguage;
        }

    });

}

/* =====================================================
   MESSAGE DISPLAY
===================================================== */

function addMessage(text, who = "bot", sources = []) {

    const message = {

        id: Date.now() + Math.random(),

        original: text,
        displayed: text,

        who,
        sources,

        translatedLanguage: currentLanguage

    };

    messages.push(message);

    renderMessage(message);

    return message;

}

function renderMessage(message) {

    if (!chat) return;

    const wrapper = document.createElement("div");

    wrapper.className = `message ${message.who}`;
    wrapper.dataset.id = message.id;

    const avatar = document.createElement("div");

    avatar.className = "avatar";

    avatar.textContent = message.who === "user"
        ? "👤"
        : selectedAvatar;

    const content = document.createElement("div");

    const bubble = document.createElement("div");

    bubble.className = "bubble";
    bubble.textContent = message.displayed;

    content.appendChild(bubble);

    if (message.sources && message.sources.length > 0) {

        const sourceBox = document.createElement("div");

        sourceBox.className = "sources";
        sourceBox.textContent = "Sources: " + message.sources.join(", ");

        content.appendChild(sourceBox);

    }

    wrapper.appendChild(avatar);
    wrapper.appendChild(content);

    chat.appendChild(wrapper);

    chat.scrollTop = chat.scrollHeight;

}

/* =====================================================
   RE-RENDER CHAT
===================================================== */

function renderAllMessages() {

    if (!chat) return;

    chat.innerHTML = "";

    messages.forEach(message => {
        renderMessage(message);
    });

}

/* =====================================================
   TRANSLATE EXISTING MESSAGES
===================================================== */

async function translateExistingMessages() {

    if (!messages.length) return;

    const changeId = ++languageChangeId;

    const batchSize = 20;

    for (let i = 0; i < messages.length; i += batchSize) {

        if (changeId !== languageChangeId) return;

        const batch = messages.slice(i, i + batchSize);

        try {

            const response = await fetch(`${API}/api/translate`, {

                method: "POST",

                headers: {
                    "Content-Type": "application/json"
                },

                body: JSON.stringify({

                    language: currentLanguage,

                    texts: batch.map(message => message.original)

                })

            });

            if (!response.ok) {
                throw new Error("Translation failed");
            }

            const data = await response.json();

            if (changeId !== languageChangeId) return;

            const translated = data.translations || [];

            batch.forEach((message, index) => {

                if (translated[index]) {

                    message.displayed = translated[index];
                    message.translatedLanguage = currentLanguage;

                }

            });

        } catch (error) {

            console.error("Translation error:", error);

        }

    }

    if (changeId === languageChangeId) {
        renderAllMessages();
    }

}

/* =====================================================
   STATUS
===================================================== */

function updateStatus(text, online = false) {

    if (!statusElement) return;

    statusElement.classList.toggle("online", online);

    const dot = statusElement.querySelector(".dot");

    statusElement.textContent = "";

    if (dot) {
        statusElement.appendChild(dot);
    }

    statusElement.appendChild(document.createTextNode(" " + text));

}

/* =====================================================
   BACKEND HEALTH CHECK
===================================================== */

async function checkConnection() {

    updateStatus(getText("checking"));

    try {

        const response = await fetch(`${API}/api/health`);

        if (!response.ok) {
            throw new Error("Backend unavailable");
        }

        updateStatus(getText("online"), true);

    } catch (error) {

        updateStatus(getText("offline"), false);

    }

}

/* =====================================================
   CHAT REQUEST
===================================================== */

async function askQuestion(question) {

    if (isLoading) return;

    const text = question.trim();

    if (!text) return;

    isLoading = true;

    if (sendButton) {
        sendButton.disabled = true;
    }

    if (voiceInputButton) {
        voiceInputButton.disabled = true;
    }

    if (questionInput) {
        questionInput.value = "";
    }

    const history = messages
        .slice(-10)
        .map(message => ({
            role: message.who === "user" ? "user" : "assistant",
            content: message.original
        }));

    addMessage(text, "user");

    const typing = document.createElement("div");

    typing.className = "typing";
    typing.textContent = getText("thinking");

    if (chat) {
        chat.appendChild(typing);
        chat.scrollTop = chat.scrollHeight;
    }

    updateStatus(typing.textContent);

    try {

        const response = await fetch(`${API}/api/chat`, {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify({

                question: text,
                language: currentLanguage,
                history

            })

        });

        if (!response.ok) {
            throw new Error("Server error");
        }

        const data = await response.json();

        if (typing.parentNode) {
            typing.remove();
        }

        const answer =
            data.answer ||
            data.response ||
            "I couldn't generate an answer.";

        addMessage(answer, "bot", data.sources || []);

        updateStatus(getText("online"), true);

        if (voiceEnabled) {
            speak(answer);
        }

    } catch (error) {

        console.error("Chat error:", error);

        if (typing.parentNode) {
            typing.remove();
        }

        addMessage(getText("error"), "bot");

        updateStatus(getText("offline"), false);

    } finally {

        isLoading = false;

        if (sendButton) {
            sendButton.disabled = false;
        }

        if (voiceInputButton) {
            voiceInputButton.disabled = false;
        }

        if (questionInput) {
            questionInput.focus();
        }

    }

}

/* =====================================================
   SEND MESSAGE
===================================================== */

if (composer) {

    composer.addEventListener("submit", (event) => {

        event.preventDefault();

        askQuestion(questionInput ? questionInput.value : "");

    });

}

if (questionInput) {

    questionInput.addEventListener("keydown", (event) => {

        if (event.key === "Enter" && !event.shiftKey) {

            event.preventDefault();

            if (composer) {
                composer.requestSubmit();
            }

        }

    });

}

/* =====================================================
   SUGGESTED TOPICS
===================================================== */

document.querySelectorAll(".chip").forEach(button => {

    button.addEventListener("click", () => {

        const question = button.dataset.q;

        if (question) {
            askQuestion(question);
        }

    });

});

/* =====================================================
   DARK MODE
===================================================== */

if (themeButton) {

    themeButton.addEventListener("click", () => {

        document.documentElement.classList.toggle("dark");

        const darkMode =
            document.documentElement.classList.contains("dark");

        localStorage.setItem(
            "vybe-theme",
            darkMode ? "dark" : "light"
        );

        themeButton.textContent = darkMode ? "☀️" : "🌙";

    });

}

function loadTheme() {

    const savedTheme = localStorage.getItem("vybe-theme");

    if (savedTheme === "dark") {

        document.documentElement.classList.add("dark");

        if (themeButton) {
            themeButton.textContent = "☀️";
        }

    }

}

/* =====================================================
   VOICE OUTPUT - AI SPEAKS
===================================================== */

function speak(text) {

    if (!("speechSynthesis" in window)) return;

    window.speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);

    utterance.lang = languageCodes[currentLanguage] || "en-US";

    if (talkingStyle === "Calm") {

        utterance.rate = 0.85;
        utterance.pitch = 0.9;

    } else if (talkingStyle === "Encouraging") {

        utterance.rate = 1.1;
        utterance.pitch = 1.15;

    } else {

        utterance.rate = 1;
        utterance.pitch = 1;

    }

    window.speechSynthesis.speak(utterance);

}

if (voiceButton) {

    voiceButton.addEventListener("click", () => {

        if (!("speechSynthesis" in window)) {

            alert("Voice output is not supported in this browser.");

            return;

        }

        voiceEnabled = !voiceEnabled;

        voiceButton.textContent = voiceEnabled ? "🔊" : "🔇";

        if (!voiceEnabled) {
            window.speechSynthesis.cancel();
        }

    });

}

/* =====================================================
   VOICE INPUT - USER SPEAKS
===================================================== */

const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;

let recognition = null;

function setListeningState(listening) {

    isListening = listening;

    if (voiceInputButton) {

        voiceInputButton.classList.toggle("listening", listening);

        voiceInputButton.textContent = listening ? "🔴" : "🎤";

        voiceInputButton.title = listening
            ? "Stop voice input"
            : "Speak your question";

    }

    if (listening) {
        updateStatus(getText("listening"));
    } else {
        updateStatus(getText("online"), true);
    }

}

if (SpeechRecognition) {

    recognition = new SpeechRecognition();

    recognition.continuous = false;
    recognition.interimResults = true;
    recognition.maxAlternatives = 1;

    recognition.onstart = () => {
        setListeningState(true);
    };

    recognition.onresult = (event) => {

        let finalTranscript = "";
        let interimTranscript = "";

        for (let i = event.resultIndex; i < event.results.length; i++) {

            const transcript = event.results[i][0].transcript;

            if (event.results[i].isFinal) {
                finalTranscript += transcript;
            } else {
                interimTranscript += transcript;
            }

        }

        if (questionInput && interimTranscript) {
            questionInput.value = finalTranscript + interimTranscript;
        }

        if (finalTranscript.trim()) {

            questionInput.value = finalTranscript.trim();

            if (composer) {
                composer.requestSubmit();
            }

        }

    };

    recognition.onerror = (event) => {

        console.error("Voice recognition error:", event.error);

        if (event.error === "not-allowed" || event.error === "service-not-allowed") {
            updateStatus(getText("microphoneError"), false);
        } else if (event.error !== "no-speech" && event.error !== "aborted") {
            updateStatus("Voice recognition error: " + event.error, false);
        }

        setListeningState(false);

    };

    recognition.onend = () => {

        setListeningState(false);

    };

}

function startVoiceInput() {

    if (!recognition) {

        alert(getText("voiceUnsupported"));

        return;

    }

    if (isLoading) return;

    if (isListening) {

        recognition.stop();

        return;

    }

    recognition.lang = languageCodes[currentLanguage] || "en-US";

    try {

        recognition.start();

    } catch (error) {

        console.error("Could not start voice recognition:", error);

        updateStatus(getText("microphoneError"), false);

    }

}

if (voiceInputButton) {

    voiceInputButton.addEventListener("click", startVoiceInput);

}

/* =====================================================
   FILE UPLOAD
===================================================== */

async function uploadFile(file) {

    if (!file) return;

    const formData = new FormData();

    formData.append("file", file);

    updateStatus("Uploading document...");

    try {

        const response = await fetch(`${API}/api/upload`, {

            method: "POST",

            body: formData

        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Upload failed");
        }

        addMessage(
            `${getText("uploadSuccess")} ${file.name}`,
            "bot"
        );

        updateStatus(getText("uploadSuccess"), true);

    } catch (error) {

        console.error("Upload error:", error);

        updateStatus(error.message, false);

    }

}

if (uploadButton && fileInput) {

    uploadButton.addEventListener("click", () => {
        fileInput.click();
    });

    fileInput.addEventListener("change", () => {

        const file = fileInput.files[0];

        if (file) {
            uploadFile(file);
        }

        fileInput.value = "";

    });

}

if (reindexButton) {

    reindexButton.addEventListener("click", async () => {

        updateStatus("Rebuilding knowledge base...");

        try {

            const response = await fetch(`${API}/api/reindex`, {
                method: "POST"
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || "Reindex failed");
            }

            addMessage(getText("reindexSuccess") + " 📚", "bot");

            updateStatus(getText("reindexSuccess"), true);

        } catch (error) {

            console.error("Reindex error:", error);

            updateStatus(error.message, false);

        }

    });

}

/* =====================================================
   INITIALISE APPLICATION
===================================================== */

function initialiseApp() {

    loadPreferences();

    loadTheme();

    updateInterface();

    if (languageSelect) {
        languageSelect.value = currentLanguage;
    }

    if (onboardingLanguage) {
        onboardingLanguage.value = currentLanguage;
    }

    if (onboardingName) {
        onboardingName.value = userName === "Friend" ? "" : userName;
    }

    if (buddyNameInput) {
        buddyNameInput.value = buddyName;
    }

    /* Restore selected avatar */

    if (avatarChoices) {

        avatarChoices.querySelectorAll("[data-avatar]").forEach(button => {

            button.classList.toggle(
                "selected",
                button.dataset.avatar === selectedAvatar
            );

        });

    }

    /* Restore talking style */

    if (styleChoices) {

        styleChoices.querySelectorAll("[data-style]").forEach(button => {

            button.classList.toggle(
                "selected",
                button.dataset.style === talkingStyle
            );

        });

    }

    /* Restore live preview */

    updateOnboardingPreview();

    const completed =
        localStorage.getItem("vybe-onboarding-complete");

    if (completed === "true") {

        closeOnboarding();

        if (chat) {
            chat.innerHTML = "";
        }

        addMessage(
            `${getGreeting()}, ${userName}! 👋 I'm ${buddyName}, your learning buddy. Ask me anything about Universal Human Values.`,
            "bot"
        );

    } else {

        openOnboarding();

    }

    checkConnection();

}

initialiseApp();

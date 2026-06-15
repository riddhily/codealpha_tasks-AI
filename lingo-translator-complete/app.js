// ── Language list ──
const LANGUAGES = [
  { code: "auto",  name: "Detect Language" },
  { code: "en",    name: "English" },
  { code: "es",    name: "Spanish" },
  { code: "fr",    name: "French" },
  { code: "de",    name: "German" },
  { code: "it",    name: "Italian" },
  { code: "pt",    name: "Portuguese" },
  { code: "nl",    name: "Dutch" },
  { code: "ru",    name: "Russian" },
  { code: "zh",    name: "Chinese (Simplified)" },
  { code: "zh-tw", name: "Chinese (Traditional)" },
  { code: "ja",    name: "Japanese" },
  { code: "ko",    name: "Korean" },
  { code: "ar",    name: "Arabic" },
  { code: "hi",    name: "Hindi" },
  { code: "bn",    name: "Bengali" },
  { code: "ur",    name: "Urdu" },
  { code: "tr",    name: "Turkish" },
  { code: "pl",    name: "Polish" },
  { code: "sv",    name: "Swedish" },
  { code: "da",    name: "Danish" },
  { code: "fi",    name: "Finnish" },
  { code: "no",    name: "Norwegian" },
  { code: "el",    name: "Greek" },
  { code: "cs",    name: "Czech" },
  { code: "ro",    name: "Romanian" },
  { code: "hu",    name: "Hungarian" },
  { code: "id",    name: "Indonesian" },
  { code: "ms",    name: "Malay" },
  { code: "th",    name: "Thai" },
  { code: "vi",    name: "Vietnamese" },
  { code: "uk",    name: "Ukrainian" },
  { code: "he",    name: "Hebrew" },
  { code: "fa",    name: "Persian" },
  { code: "sw",    name: "Swahili" },
  { code: "tl",    name: "Filipino" },
  { code: "gu",    name: "Gujarati" },
  { code: "mr",    name: "Marathi" },
  { code: "ta",    name: "Tamil" },
  { code: "te",    name: "Telugu" },
  { code: "kn",    name: "Kannada" },
  { code: "ml",    name: "Malayalam" },
  { code: "pa",    name: "Punjabi" },
  { code: "af",    name: "Afrikaans" },
  { code: "sq",    name: "Albanian" },
  { code: "hy",    name: "Armenian" },
  { code: "az",    name: "Azerbaijani" },
  { code: "eu",    name: "Basque" },
  { code: "be",    name: "Belarusian" },
  { code: "bs",    name: "Bosnian" },
  { code: "bg",    name: "Bulgarian" },
  { code: "ca",    name: "Catalan" },
  { code: "hr",    name: "Croatian" },
  { code: "et",    name: "Estonian" },
  { code: "gl",    name: "Galician" },
  { code: "ka",    name: "Georgian" },
  { code: "is",    name: "Icelandic" },
  { code: "ga",    name: "Irish" },
  { code: "lv",    name: "Latvian" },
  { code: "lt",    name: "Lithuanian" },
  { code: "mk",    name: "Macedonian" },
  { code: "mt",    name: "Maltese" },
  { code: "ne",    name: "Nepali" },
  { code: "sk",    name: "Slovak" },
  { code: "sl",    name: "Slovenian" },
  { code: "sr",    name: "Serbian" },
];

// ── DOM refs ──
const sourceLangEl   = document.getElementById("sourceLang");
const targetLangEl   = document.getElementById("targetLang");
const swapBtn        = document.getElementById("swapBtn");
const sourceTextEl   = document.getElementById("sourceText");
const translationOut = document.getElementById("translationOutput");
const translateBtn   = document.getElementById("translateBtn");
const charCountEl    = document.getElementById("charCount");
const clearBtn       = document.getElementById("clearBtn");
const copyBtn        = document.getElementById("copyBtn");
const copyFeedback   = document.getElementById("copyFeedback");
const statusBar      = document.getElementById("statusBar");
const sourceTtsBtn   = document.getElementById("sourceTtsBtn");
const targetTtsBtn   = document.getElementById("targetTtsBtn");
const chips          = document.querySelectorAll(".chip");

const MAX_CHARS = 5000;
let currentTranslation = "";
let ttsUtterance = null;

// ── Populate selects ──
function populateSelects() {
  LANGUAGES.forEach(({ code, name }, i) => {
    const opt1 = new Option(name, code);
    const opt2 = new Option(name, code);
    sourceLangEl.appendChild(opt1);
    if (code !== "auto") targetLangEl.appendChild(opt2);
  });
  sourceLangEl.value = "auto";
  targetLangEl.value = "es";
}

// ── Char counter ──
sourceTextEl.addEventListener("input", () => {
  const len = sourceTextEl.value.length;
  charCountEl.textContent = `${len} / ${MAX_CHARS}`;
  if (len > MAX_CHARS) {
    sourceTextEl.value = sourceTextEl.value.slice(0, MAX_CHARS);
    charCountEl.textContent = `${MAX_CHARS} / ${MAX_CHARS}`;
  }
});

// ── Clear ──
clearBtn.addEventListener("click", () => {
  sourceTextEl.value = "";
  charCountEl.textContent = "0 / 5000";
  translationOut.innerHTML = '<span class="placeholder-text">Your translation will appear here…</span>';
  translationOut.classList.remove("has-text");
  currentTranslation = "";
  statusBar.textContent = "";
  sourceTextEl.focus();
});

// ── Swap ──
swapBtn.addEventListener("click", () => {
  const srcLang = sourceLangEl.value;
  const tgtLang = targetLangEl.value;

  // Swap language selects (can't set source to "auto" when swapping)
  if (srcLang !== "auto") {
    // Check if source lang exists in target select
    const srcExistsInTarget = [...targetLangEl.options].some(o => o.value === srcLang);
    const tgtExistsInSource = [...sourceLangEl.options].some(o => o.value === tgtLang);
    if (srcExistsInTarget && tgtExistsInSource) {
      sourceLangEl.value = tgtLang;
      targetLangEl.value = srcLang;
    }
  }

  // Swap text
  if (currentTranslation) {
    sourceTextEl.value = currentTranslation;
    charCountEl.textContent = `${currentTranslation.length} / ${MAX_CHARS}`;
    translationOut.innerHTML = '<span class="placeholder-text">Your translation will appear here…</span>';
    translationOut.classList.remove("has-text");
    currentTranslation = "";
  }
});

// ── Translate via Claude API ──
async function translate() {
  const text = sourceTextEl.value.trim();
  if (!text) { showStatus("Please enter some text to translate.", "error"); return; }

  const srcLang = sourceLangEl.options[sourceLangEl.selectedIndex].text;
  const tgtLang = targetLangEl.options[targetLangEl.selectedIndex].text;

  // Loading state
  translateBtn.classList.add("loading");
  translateBtn.innerHTML = `<span class="spinner"></span><span class="btn-text">Translating…</span>`;
  statusBar.textContent = "";

  const prompt = sourceLangEl.value === "auto"
    ? `Translate the following text into ${tgtLang}. Return ONLY the translated text, nothing else — no explanations, no quotes, no preamble.\n\n${text}`
    : `Translate the following text from ${srcLang} into ${tgtLang}. Return ONLY the translated text, nothing else — no explanations, no quotes, no preamble.\n\n${text}`;

  try {
    const res = await fetch("https://api.anthropic.com/v1/messages", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        model: "claude-sonnet-4-6",
        max_tokens: 1000,
        messages: [{ role: "user", content: prompt }],
      }),
    });

    if (!res.ok) {
      const err = await res.json().catch(() => ({}));
      throw new Error(err.error?.message || `API error ${res.status}`);
    }

    const data = await res.json();
    const result = data.content.map(b => b.text || "").join("").trim();

    currentTranslation = result;
    translationOut.textContent = result;
    translationOut.classList.add("has-text");
    statusBar.textContent = "";

  } catch (err) {
    showStatus("Translation failed: " + err.message, "error");
  } finally {
    translateBtn.classList.remove("loading");
    translateBtn.innerHTML = `<span class="btn-text">Translate</span><span class="btn-icon">✨</span>`;
  }
}

translateBtn.addEventListener("click", translate);

// Ctrl/Cmd + Enter shortcut
sourceTextEl.addEventListener("keydown", (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === "Enter") translate();
});

// ── Copy ──
copyBtn.addEventListener("click", async () => {
  if (!currentTranslation) return;
  try {
    await navigator.clipboard.writeText(currentTranslation);
    copyFeedback.textContent = "Copied!";
    copyFeedback.classList.add("show");
    setTimeout(() => copyFeedback.classList.remove("show"), 2000);
  } catch {
    // fallback
    const ta = document.createElement("textarea");
    ta.value = currentTranslation;
    document.body.appendChild(ta);
    ta.select();
    document.execCommand("copy");
    ta.remove();
    copyFeedback.textContent = "Copied!";
    copyFeedback.classList.add("show");
    setTimeout(() => copyFeedback.classList.remove("show"), 2000);
  }
});

// ── TTS ──
function speak(text, btn) {
  if (!("speechSynthesis" in window)) {
    showStatus("Text-to-speech is not supported in your browser.", "error");
    return;
  }
  if (window.speechSynthesis.speaking) {
    window.speechSynthesis.cancel();
    document.querySelectorAll(".tts-btn").forEach(b => b.classList.remove("speaking"));
    return;
  }
  if (!text.trim()) return;

  const utt = new SpeechSynthesisUtterance(text);
  utt.onstart  = () => btn.classList.add("speaking");
  utt.onend    = () => btn.classList.remove("speaking");
  utt.onerror  = () => btn.classList.remove("speaking");
  window.speechSynthesis.speak(utt);
}

sourceTtsBtn.addEventListener("click", () => speak(sourceTextEl.value, sourceTtsBtn));
targetTtsBtn.addEventListener("click", () => speak(currentTranslation, targetTtsBtn));

// ── Quick phrases ──
chips.forEach(chip => {
  chip.addEventListener("click", () => {
    sourceTextEl.value = chip.dataset.text;
    charCountEl.textContent = `${chip.dataset.text.length} / ${MAX_CHARS}`;
    sourceTextEl.focus();
  });
});

// ── Status helper ──
function showStatus(msg, type = "error") {
  statusBar.textContent = msg;
  statusBar.style.color = type === "error" ? "var(--rose-deep)" : "var(--mint-deep)";
}

// ── Init ──
populateSelects();

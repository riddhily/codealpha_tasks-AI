/**
 * chat.js  –  Chat UI controller
 * ─────────────────────────────────────────────────────────────────────────────
 * Depends on: faq-data.js → FAQ_DB
 *             nlp.js      → NLP_VECTORS, findBestMatch, tokenize
 * ─────────────────────────────────────────────────────────────────────────────
 */

/* ── State ───────────────────────────────────────────────────────────────── */
let activeTopic   = 'all';
let filteredFAQs  = FAQ_DB;
let isBotTyping   = false;

/* ── DOM refs ────────────────────────────────────────────────────────────── */
const messagesEl = document.getElementById('messages');
const inputEl    = document.getElementById('user-input');
const sendBtn    = document.getElementById('send-btn');

/* ── Helpers ─────────────────────────────────────────────────────────────── */
function escHtml(str) {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function scrollToBottom() {
  messagesEl.scrollTo({ top: messagesEl.scrollHeight, behavior: 'smooth' });
}

function getSuggestions(topic, count = 3) {
  const pool = topic === 'all' ? FAQ_DB : FAQ_DB.filter(f => f.topic === topic);
  return pool.slice(0, count).map(f => f.q);
}

/* ── Render: User Bubble ─────────────────────────────────────────────────── */
function renderUserMessage(text) {
  const div = document.createElement('div');
  div.className = 'msg user';
  div.setAttribute('role', 'listitem');
  div.innerHTML = `
    <div class="msg-avatar" aria-hidden="true"><i class="ti ti-user"></i></div>
    <div class="bubble">${escHtml(text)}</div>
  `;
  messagesEl.appendChild(div);
  scrollToBottom();
}

/* ── Render: Bot Bubble ──────────────────────────────────────────────────── */
function renderBotMessage(text, score = null, suggestions = []) {
  const div = document.createElement('div');
  div.className = 'msg bot';
  div.setAttribute('role', 'listitem');

  // Confidence bar (only shown when there is a score)
  const confPct     = score !== null ? Math.min(100, Math.round(score * 200)) : null;
  const confColor   = confPct >= 70 ? '#1D9E75' : confPct >= 40 ? '#EF9F27' : '#E24B4A';
  const confHtml    = confPct !== null
    ? `<div class="confidence">
         <div class="conf-bar"><div class="conf-fill" style="width:${confPct}%;background:${confColor}"></div></div>
         <span>Confidence ${confPct}%</span>
       </div>`
    : '';

  // Suggestion chips
  const sugHtml = suggestions.length
    ? `<div class="suggestions" role="list" aria-label="Related questions">
         ${suggestions.map(s =>
           `<button class="suggestion-btn" role="listitem" onclick="submitQuestion(this)"
                   data-q="${escHtml(s)}">
              <i class="ti ti-message-circle" aria-hidden="true"></i>${escHtml(s)}
            </button>`
         ).join('')}
       </div>`
    : '';

  div.innerHTML = `
    <div class="msg-avatar" aria-hidden="true"><i class="ti ti-robot"></i></div>
    <div>
      <div class="bubble">${escHtml(text)}</div>
      ${confHtml}
      ${sugHtml}
    </div>
  `;
  messagesEl.appendChild(div);
  scrollToBottom();
}

/* ── Render: Typing Indicator ────────────────────────────────────────────── */
function showTyping() {
  const div = document.createElement('div');
  div.className = 'msg bot';
  div.id = 'typing-indicator';
  div.setAttribute('aria-label', 'Bot is typing');
  div.innerHTML = `
    <div class="msg-avatar" aria-hidden="true"><i class="ti ti-robot"></i></div>
    <div class="bubble">
      <div class="typing" aria-hidden="true">
        <span></span><span></span><span></span>
      </div>
    </div>
  `;
  messagesEl.appendChild(div);
  scrollToBottom();
}

function hideTyping() {
  const el = document.getElementById('typing-indicator');
  if (el) el.remove();
}

/* ── Topic Filter ────────────────────────────────────────────────────────── */
document.getElementById('topic-bar').addEventListener('click', e => {
  const pill = e.target.closest('.topic-pill');
  if (!pill) return;

  const topic = pill.dataset.topic;
  activeTopic  = topic;
  filteredFAQs = topic === 'all' ? FAQ_DB : FAQ_DB.filter(f => f.topic === topic);

  document.querySelectorAll('.topic-pill').forEach(p => p.classList.remove('active'));
  pill.classList.add('active');

  const msg = topic === 'all'
    ? 'Showing all FAQ topics. Ask me anything!'
    : `Now filtering by "${topic}". Ask a related question!`;

  renderBotMessage(msg, null, getSuggestions(topic));
});

/* ── Send Logic ──────────────────────────────────────────────────────────── */
function handleSend() {
  const text = inputEl.value.trim();
  if (!text || isBotTyping) return;

  inputEl.value = '';
  inputEl.style.height = 'auto';
  inputEl.focus();

  renderUserMessage(text);
  isBotTyping = true;
  sendBtn.disabled = true;
  showTyping();

  // Simulate a short processing delay for UX realism
  setTimeout(() => {
    hideTyping();
    isBotTyping  = false;
    sendBtn.disabled = false;

    const result = findBestMatch(text, filteredFAQs, NLP_VECTORS);

    if (!result) {
      renderBotMessage(
        'I couldn\'t find a great match for that question. Try rephrasing, or switch to a different topic filter above. You can also contact our support team directly!',
        null,
        ['How do I contact customer support?', 'Is there a knowledge base?']
      );
    } else {
      const { match, score, runners } = result;
      const suggestions = runners.map(r => r.q);
      renderBotMessage(match.a, score, suggestions);
    }
  }, 650 + Math.random() * 300);
}

/* ── Suggestion Chip Click ───────────────────────────────────────────────── */
function submitQuestion(btnOrText) {
  const q = typeof btnOrText === 'string' ? btnOrText : btnOrText.dataset.q;
  if (!q) return;
  inputEl.value = q;
  handleSend();
}

/* ── Keyboard & Auto-resize ──────────────────────────────────────────────── */
inputEl.addEventListener('keydown', e => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    handleSend();
  }
});

inputEl.addEventListener('input', function () {
  this.style.height = 'auto';
  this.style.height = Math.min(this.scrollHeight, 80) + 'px';
});

sendBtn.addEventListener('click', handleSend);

/* ── Welcome Message ─────────────────────────────────────────────────────── */
renderBotMessage(
  'Hi! I\'m your FAQ assistant powered by TF-IDF cosine similarity. Ask me anything about accounts, billing, shipping, products, returns, or support — or click a suggestion below to get started.',
  null,
  getSuggestions('all')
);

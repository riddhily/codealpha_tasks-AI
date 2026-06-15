# FAQ Chatbot — NLP Powered

A fully client-side FAQ chatbot using **TF-IDF + Cosine Similarity** for intelligent question matching. No server, no API keys, no build step — just open `index.html` in a browser.

---

## Features

- **NLP pipeline** — tokenization, stopword removal, TF-IDF vectorisation, cosine similarity matching
- **Confidence score** — colour-coded bar showing how well the query matched (green / amber / red)
- **Topic filters** — narrow the knowledge base by category (Account, Billing, Shipping, etc.)
- **Suggestion chips** — clickable follow-up questions after every bot response
- **Dark mode** — automatically respects `prefers-color-scheme`
- **Responsive** — full-screen on mobile (≤ 520 px)
- **Zero dependencies** — no npm, no bundler, no framework

---

## Project Structure

```
faq-chatbot/
├── index.html     # App shell & layout
├── style.css      # All styles (light + dark mode)
├── faq-data.js    # Knowledge base (FAQ_DB array)
├── nlp.js         # NLP engine: tokenize → TF-IDF → cosine similarity
├── chat.js        # Chat UI controller
└── README.md      # This file
```

---

## How to Run

1. Unzip the project folder.
2. Open `index.html` in any modern browser (Chrome, Firefox, Safari, Edge).
3. No internet connection required after the page loads (Tabler Icons font loads from CDN on first load).

---

## How the NLP Works

### 1. Tokenisation (`nlp.js → tokenize`)
```
"How do I reset my password?" 
→ ["reset", "password"]
```
- Lowercases the input
- Strips punctuation
- Removes ~70 common English stopwords

### 2. TF-IDF Vectorisation (`nlp.js → buildTfidfVectors`)
Each FAQ entry (question + synonym tags) is converted into a weighted vector:

```
TF  = count(term in doc) / total_terms_in_doc
IDF = log((N + 1) / (doc_frequency + 1))   ← smoothed
weight = TF × IDF
```

Rare, specific terms (e.g. "prorate") get high weight; common terms (e.g. "account") get lower weight.

### 3. Cosine Similarity (`nlp.js → cosineSimilarity`)
The user's query is vectorised (TF only) and compared with every FAQ vector:

```
similarity = (v1 · v2) / (|v1| × |v2|)
```

Result is in [0, 1]. Queries with no overlap score 0; perfect matches score 1.

### 4. Ranking & Display (`chat.js → handleSend`)
- The highest-scoring FAQ above the minimum threshold (0.01) is returned as the answer.
- The next 1–2 runners-up are offered as "related questions" suggestion chips.
- Confidence % = `min(score × 200, 100)`.

---

## Adding / Editing FAQs

Open `faq-data.js` and add an entry to `FAQ_DB`:

```js
{
  id: 21,               // unique integer
  topic: 'billing',     // must match a topic pill in index.html
  q: 'Do you offer student discounts?',
  a: 'Yes! Students with a valid .edu email get 30% off any plan. ...',
  tags: ['student', 'edu', 'discount', 'university', 'college']
}
```

**Tips for better matching:**
- Add synonyms users might naturally type in `tags`
- Keep answers concise and action-oriented
- Use the same `topic` values: `account`, `billing`, `shipping`, `product`, `returns`, `support`

To add a new topic category, also add a pill button in `index.html`:
```html
<button class="topic-pill" data-topic="technical">Technical</button>
```

---

## Extending the Project

| Goal | Approach |
|---|---|
| Larger knowledge base | Add more entries to `FAQ_DB` |
| Smarter matching | Integrate a Python backend with `spaCy` + `scikit-learn TfidfVectorizer` |
| Semantic search | Replace cosine sim with embeddings (e.g. `sentence-transformers`) |
| AI fallback | Call Anthropic / OpenAI API when confidence < 30% |
| Persistence | Store chat history in `localStorage` |
| Admin panel | Build a UI to add/edit FAQs without touching the JS file |

---

## Browser Support

Works in all modern browsers. No polyfills needed.

| Browser | Supported |
|---|---|
| Chrome 90+ | ✅ |
| Firefox 88+ | ✅ |
| Safari 14+ | ✅ |
| Edge 90+ | ✅ |

---

## License

MIT — free to use, modify, and distribute.

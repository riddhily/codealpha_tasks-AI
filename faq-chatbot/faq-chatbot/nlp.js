/**
 * nlp.js  –  Lightweight NLP engine (no external dependencies)
 * ─────────────────────────────────────────────────────────────────────────────
 * Pipeline:
 *   1. Tokenize   – lowercase, strip punctuation, split on whitespace
 *   2. Clean      – remove stopwords, discard single-char tokens
 *   3. TF-IDF     – weight each token by term frequency × inverse doc frequency
 *   4. Cosine sim – measure angle between query vector and each FAQ vector
 * ─────────────────────────────────────────────────────────────────────────────
 */

/* ── Stopwords ───────────────────────────────────────────────────────────── */
const STOPWORDS = new Set([
  'a','an','the','is','it','in','on','of','to','do','i','me','my',
  'how','what','where','when','can','will','you','your','we','our',
  'be','at','by','for','or','and','this','that','with','from','not',
  'no','are','was','have','has','its','their','them','they','am',
  'but','so','if','up','use','get','via','any','all','as','into',
  'also','just','more','some','he','she','his','her','did','does',
  'been','being','about','which','who','whom','would','could','should',
  'than','then','there','these','those','only','after','before','over',
  'under','such','very','here','now','too','out','off','got','own',
]);

/* ── Tokenize ────────────────────────────────────────────────────────────── */
/**
 * Converts a raw string into cleaned tokens.
 * @param {string} text
 * @returns {string[]}
 */
function tokenize(text) {
  return text
    .toLowerCase()
    .replace(/[^a-z0-9\s]/g, ' ')
    .split(/\s+/)
    .filter(w => w.length > 1 && !STOPWORDS.has(w));
}

/* ── Build Document Corpus ───────────────────────────────────────────────── */
/**
 * Turns FAQ_DB entries into token arrays (question + tags combined).
 * @param {Array} faqs
 * @returns {Array<{id:number, tokens:string[]}>}
 */
function buildCorpus(faqs) {
  return faqs.map(f => {
    const combined = f.q + ' ' + (f.tags || []).join(' ');
    return { id: f.id, tokens: tokenize(combined) };
  });
}

/* ── TF-IDF Vectorisation ────────────────────────────────────────────────── */
/**
 * Computes TF-IDF weight vectors for every document in the corpus.
 *
 * TF  = (count of term in doc) / (total terms in doc)
 * IDF = log((N + 1) / (df + 1))   ← smoothed to avoid division by zero
 *
 * @param {Array<{id:number, tokens:string[]}>} corpus
 * @returns {Array<{id:number, vec:Object}>}
 */
function buildTfidfVectors(corpus) {
  const N = corpus.length;

  // Document frequency: how many docs contain each term
  const df = {};
  corpus.forEach(doc => {
    const unique = new Set(doc.tokens);
    unique.forEach(t => { df[t] = (df[t] || 0) + 1; });
  });

  return corpus.map(doc => {
    // Term frequency within this document
    const tf = {};
    doc.tokens.forEach(t => { tf[t] = (tf[t] || 0) + 1; });

    const vec = {};
    Object.keys(tf).forEach(t => {
      const termFreq = tf[t] / doc.tokens.length;
      const invDocFreq = Math.log((N + 1) / ((df[t] || 0) + 1));
      vec[t] = termFreq * invDocFreq;
    });

    return { id: doc.id, vec };
  });
}

/* ── Query Vector ────────────────────────────────────────────────────────── */
/**
 * Builds a simple TF vector for the user's query (no IDF — keeps it fast).
 * @param {string[]} tokens
 * @returns {Object}
 */
function buildQueryVector(tokens) {
  const tf = {};
  tokens.forEach(t => { tf[t] = (tf[t] || 0) + 1; });
  const vec = {};
  Object.keys(tf).forEach(t => { vec[t] = tf[t] / tokens.length; });
  return vec;
}

/* ── Cosine Similarity ───────────────────────────────────────────────────── */
/**
 * Measures the cosine of the angle between two sparse vectors.
 * Returns a value in [0, 1] — 1 = identical, 0 = no overlap.
 * @param {Object} v1
 * @param {Object} v2
 * @returns {number}
 */
function cosineSimilarity(v1, v2) {
  let dot = 0, mag1 = 0, mag2 = 0;
  const allKeys = new Set([...Object.keys(v1), ...Object.keys(v2)]);

  allKeys.forEach(k => {
    const a = v1[k] || 0;
    const b = v2[k] || 0;
    dot  += a * b;
    mag1 += a * a;
    mag2 += b * b;
  });

  return (mag1 && mag2) ? dot / (Math.sqrt(mag1) * Math.sqrt(mag2)) : 0;
}

/* ── Main Matching Function ──────────────────────────────────────────────── */
/**
 * Finds the best-matching FAQ for a user query, filtered by active topic.
 *
 * @param {string}  query        – raw user input
 * @param {Array}   faqPool      – subset of FAQ_DB to search in
 * @param {Array}   tfidfVectors – pre-built TF-IDF vectors for ALL FAQs
 * @returns {{ match:Object, score:number, runners:Array }|null}
 */
function findBestMatch(query, faqPool, tfidfVectors) {
  const tokens = tokenize(query);
  if (!tokens.length) return null;

  const qVec = buildQueryVector(tokens);

  const scored = faqPool.map(faq => {
    const docVec = tfidfVectors.find(v => v.id === faq.id);
    const score  = docVec ? cosineSimilarity(qVec, docVec.vec) : 0;
    return { faq, score };
  });

  scored.sort((a, b) => b.score - a.score);

  const MIN_SCORE = 0.01;
  if (!scored.length || scored[0].score < MIN_SCORE) return null;

  return {
    match:   scored[0].faq,
    score:   scored[0].score,
    runners: scored.slice(1, 3).filter(r => r.score > 0.005).map(r => r.faq),
  };
}

/* ── Initialise Corpus on Load ───────────────────────────────────────────── */
// FAQ_DB is loaded before this file (see index.html script order).
const NLP_CORPUS  = buildCorpus(FAQ_DB);
const NLP_VECTORS = buildTfidfVectors(NLP_CORPUS);

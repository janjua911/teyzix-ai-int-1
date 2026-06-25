"""
AI-Powered Document Summarization System
Task ID: AI-INT-1 | Teyzix Core Internship (June Batch)
Author: Hassan AFZAL
"""

import re
import math
import string
from collections import Counter

import nltk

# Auto-download all required NLTK resources silently
for _resource in ["punkt", "punkt_tab", "stopwords"]:
    try:
        nltk.data.find(f"tokenizers/{_resource}" if _resource != "stopwords" else f"corpora/{_resource}")
    except LookupError:
        nltk.download(_resource, quiet=True)

from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords

# ─── Preprocessing ────────────────────────────────────────────────────────────

def preprocess_text(text: str) -> list[str]:
    """Lowercase, remove punctuation, tokenize, remove stopwords."""
    text = text.lower()
    text = text.translate(str.maketrans("", "", string.punctuation))
    tokens = word_tokenize(text)
    stop_words = set(stopwords.words("english"))
    tokens = [t for t in tokens if t.isalpha() and t not in stop_words]
    return tokens


def segment_sentences(text: str) -> list[str]:
    """Split text into clean sentences."""
    sentences = sent_tokenize(text)
    sentences = [s.strip() for s in sentences if len(s.split()) > 3]
    return sentences


# ─── TF-IDF Scoring ───────────────────────────────────────────────────────────

def compute_tf(tokens: list[str]) -> dict:
    """Term Frequency for a list of tokens."""
    count = Counter(tokens)
    total = len(tokens) if tokens else 1
    return {word: freq / total for word, freq in count.items()}


def compute_idf(sentences: list[str]) -> dict:
    """Inverse Document Frequency across sentences."""
    N = len(sentences)
    idf = {}
    all_words = set()
    sentence_word_sets = []

    for sent in sentences:
        tokens = preprocess_text(sent)
        word_set = set(tokens)
        sentence_word_sets.append(word_set)
        all_words.update(word_set)

    for word in all_words:
        doc_count = sum(1 for ws in sentence_word_sets if word in ws)
        idf[word] = math.log((N + 1) / (doc_count + 1)) + 1  # smoothed

    return idf


def score_sentences_tfidf(sentences: list[str], idf: dict) -> dict:
    """Score each sentence using average TF-IDF of its words."""
    scores = {}
    for i, sent in enumerate(sentences):
        tokens = preprocess_text(sent)
        if not tokens:
            scores[i] = 0.0
            continue
        tf = compute_tf(tokens)
        tfidf_score = sum(tf[w] * idf.get(w, 0) for w in tf)
        scores[i] = tfidf_score / len(tokens)
    return scores


def score_sentences_frequency(sentences: list[str]) -> dict:
    """Score sentences using raw word frequency."""
    all_tokens = []
    for sent in sentences:
        all_tokens.extend(preprocess_text(sent))

    freq = Counter(all_tokens)
    max_freq = max(freq.values()) if freq else 1
    normalized = {w: f / max_freq for w, f in freq.items()}

    scores = {}
    for i, sent in enumerate(sentences):
        tokens = preprocess_text(sent)
        scores[i] = sum(normalized.get(t, 0) for t in tokens) / (len(tokens) or 1)
    return scores


# ─── Summarization ────────────────────────────────────────────────────────────

def summarize(
    text: str,
    ratio: float = 0.3,
    method: str = "tfidf",
    max_sentences: int = None,
) -> dict:
    """
    Extractive summarization.

    Parameters
    ----------
    text        : input document text
    ratio       : fraction of sentences to keep (0.0–1.0)
    method      : 'tfidf' or 'frequency'
    max_sentences: override ratio with a fixed sentence count

    Returns
    -------
    dict with keys: summary, original_sentences, selected_indices, scores
    """
    if not text or not text.strip():
        raise ValueError("Input text is empty.")

    sentences = segment_sentences(text)
    if len(sentences) < 2:
        return {
            "summary": text.strip(),
            "original_sentences": sentences,
            "selected_indices": [0],
            "scores": {0: 1.0},
        }

    if method == "tfidf":
        idf = compute_idf(sentences)
        scores = score_sentences_tfidf(sentences, idf)
    else:
        scores = score_sentences_frequency(sentences)

    n = max_sentences or max(1, round(len(sentences) * ratio))
    n = min(n, len(sentences))

    ranked = sorted(scores, key=scores.get, reverse=True)
    selected = sorted(ranked[:n])  # preserve original order

    summary = " ".join(sentences[i] for i in selected)

    return {
        "summary": summary,
        "original_sentences": sentences,
        "selected_indices": selected,
        "scores": scores,
    }


# ─── Analytics ────────────────────────────────────────────────────────────────

def analyze_document(text: str, top_n: int = 10) -> dict:
    """
    Word frequency analysis and keyword extraction.

    Returns top_n keywords and sentence importance scores.
    """
    tokens = preprocess_text(text)
    freq = Counter(tokens)
    total = len(tokens) or 1

    top_keywords = freq.most_common(top_n)
    word_frequency = {w: round(c / total, 4) for w, c in top_keywords}

    sentences = segment_sentences(text)
    idf = compute_idf(sentences)
    sentence_scores = score_sentences_tfidf(sentences, idf)
    importance = {
        sentences[i]: round(s, 4)
        for i, s in sorted(sentence_scores.items(), key=lambda x: -x[1])
    }

    return {
        "total_words": len(word_tokenize(text)),
        "unique_words": len(set(tokens)),
        "total_sentences": len(sentences),
        "top_keywords": top_keywords,
        "word_frequency": word_frequency,
        "sentence_importance": importance,
    }
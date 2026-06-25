# AI Document Summarization System
**Teyzix Core Internship — Task AI-INT-1**
Built by Hassan | FA23-BAI-019 | COMSATS University Islamabad

Paste or upload a document and get a clean, short summary in seconds. Uses TF-IDF and frequency-based NLP to extract the most important sentences.

---

## Quick Start

**1. Install dependencies**
```bash
pip install nltk PyPDF2 streamlit
```

**2. Run the app**
```bash
streamlit run app.py
```
Opens automatically at `http://localhost:8501`

---

## What It Does

- Accepts `.txt`, `.pdf`, or pasted text
- Cleans and preprocesses text (stopword removal, tokenization)
- Scores sentences using **TF-IDF** or **word frequency**
- Returns a summary with adjustable length
- Shows top keywords, compression rate, and sentence scores
- Export summary as `.txt`

---

## Project Files

| File | Purpose |
|---|---|
| `app.py` | Streamlit web UI — run this |
| `summarizer.py` | Core NLP logic (TF-IDF, scoring) |
| `file_handler.py` | Load .txt/.pdf, export summary |
| `main.py` | CLI version (optional) |
| `sample_document.txt` | Test document |
| `sample_summary.txt` | Example output |

---

## CLI (Optional)
```bash
python main.py --file sample_document.txt --ratio 0.3 --method tfidf
python main.py --file report.pdf --ratio 0.4 --export output.txt
```

---

## Tech Stack
Python · NLTK · Streamlit · PyPDF2

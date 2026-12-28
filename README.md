# CodeAlpha FAQ Chatbot

## Project Overview

An NLP-based FAQ chatbot developed as part of the CodeAlpha Artificial Intelligence Internship. It preprocesses user queries, ranks candidate answers using TF-IDF cosine similarity, deduplicates multi-match results, and serves responses through an interactive Streamlit interface.

## Features

- Text preprocessing with NLTK (lowercasing, URL/email removal, tokenization, negation-preserving stopword filtering, and lemmatization)
- TF-IDF vectorization (`ngram_range=(1, 2)`, `sublinear_tf=True`) with cosine similarity matching
- Deduplicated `top_k` alternative answers shown in an expander for moderate matches (`20%–65%`)
- Configurable match threshold (`0.20`) and low-confidence warning flag (`< 0.55`)
- Interactive Streamlit chat UI with session history and cache/chat reset controls
- Dataset validation script (`test_json.py`)

## Technologies Used

- Python
- NLTK
- Scikit-learn
- NumPy
- Streamlit

## Project Structure

```text
CodeAlpha_FAQChatbot/
|-- app.py
|-- chatbot.py
|-- preprocessing.py
|-- test_json.py
|-- faqs.json
|-- requirements.txt
|-- README.md
```

## Installation

1. Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

2. Open the project directory:

```bash
cd CodeAlpha_FAQChatbot
```

3. Create and activate a virtual environment (Windows PowerShell):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Validate the FAQ dataset (currently 25 FAQs / 83 question variations):

```bash
python test_json.py
```

## Run the Application

```bash
streamlit run app.py
```

## How It Works

1. The user submits a question in Streamlit or the CLI test loop.
2. `TextPreprocessor.clean_text()` normalizes and lemmatizes the input while preserving negation terms.
3. `FAQChatbot` scores the query against TF-IDF vectors using cosine similarity and deduplicates results by FAQ ID.
4. Responses below `0.20` return an unmatched fallback; matches between `0.20` and `0.55` include a confidence caveat and surface related alternatives.

## Limitations & Future Work

- Lexical matching (TF-IDF + n-grams) can still struggle with subtle negations, heavy typos, or out-of-domain phrasing compared to dense embeddings.
- Future iterations can add a `SentenceTransformers` + FAISS/cosine re-ranker and an automated `eval.py` benchmark over edge-case prompts.

## Internship Notes

- Program: CodeAlpha Artificial Intelligence Internship (guidelines specify completing 2 or 3 of the 4 tasks and submitting via the WhatsApp group form).
- Contact: `www.codealpha.tech` | WhatsApp: `+91 9336576683` | Email: `services@codealpha.tech`, `services.codealpha@gmail.com`

## Author

Atharva Unde   
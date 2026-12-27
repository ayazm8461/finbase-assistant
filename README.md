# FinBase Customer Support Assistant

A RAG chatbot that answers customer questions from six FinBase PDFs, shows its sources and says when it cannot find an answer.

**Live app:** (https://finbase-assistant-dv8sufmksjmbfe9vz8f9zc.streamlit.app/)
**Video:**  (https://drive.google.com/file/d/1Di_NyOvc81KnPA7bjsKKgNhgWAm1Rmju/view?usp=drive_link)

## Architecture

```mermaid
flowchart TD
  A[6 PDFs] --> B[Extract and clean: PyMuPDF] --> C[Chunk by section and FAQ]
  C --> D[Embeddings: all-MiniLM-L6-v2] --> E[(ChromaDB)]
  Q[Question in Streamlit] --> R[Rewrite follow-up: Gemini] --> S[Search top 5]
  E --> S --> G[Gemini answers from passages only] --> H[Answer and sources]
```

## Design choices
- **Preprocessing:** repairs the rupee sign, removes markdown symbols and splits at section headings.
- **Chunking:** up to about 800 characters, one line of overlap, each FAQ separate, exact duplicates removed.
- **Retrieval:** cosine similarity; repeated FAQs are filtered out of the results.
- **LLM:** Gemini (`gemini-3.5-flash-lite` by default).
- **Hallucination control:** answers only from retrieved passages; replies "not found" otherwise. Source file, page and section come from stored metadata.

## Setup (Windows, Python 3.12)
```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Environment variables
| Name | Purpose |
|---|---|
| `GEMINI_API_KEY` | Required. Put it in a `.env` file locally. |
| `GEMINI_MODEL` | Optional. Changes the model. |

## Evaluation
`python evaluate.py` runs 21 answerable and 3 unanswerable questions. Full output: `results.csv`.

| Metric | Result |
|---|---|
| Correct PDF in top 5 | ADD |
| Correct PDF ranked first | ADD |
| MRR | ADD |
| Answers passed | ADD |

Retrieval is scored by PDF, not by exact passage. Answers are scored by key words and should also be checked by hand.

## Limitations
- PDF tables are read as separate lines.
- No relevance threshold; refusal depends on the model.
- Follow-up history lasts only for the browser session.
- The test set is small.

## Future improvements
Better table extraction, hybrid keyword search, reranking and passage-level evaluation.

# Product Requirements Document (PRD)
**Product Name:** CharakaCheck (Ayurvedic Plagiarism Detection Tool)  
**Version:** v1.0 (Prototype / Demo)  
**Assignment:** AI Builder Assignment — AI Garage  
**Deliverable:** PRD + Live Demo URL  

---

## 1. Problem Statement

Plagiarism detection in academic publishing is largely solved for Western STEM journals by tools like Turnitin, iThenticate, and Copyleaks. However, **these tools consistently fail on Ayurvedic and AYUSH research articles**, producing unusable results.

Why generic plagiarism engines fail specifically for Ayurveda:

| Failure Mode | Impact |
|---|---|
| **Canonical Reference Noise Floor** | Ayurvedic papers quote classical texts (*Charaka Samhita*, *Sushruta Samhita*, *Ashtanga Hridaya*) and standardized pharmacopoeial recipes (e.g., *Triphala churna*, *Chyawanprash*). Turnitin-style n-gram matching flags 60%–85% of such papers as plagiarized because it does not know these are legitimate citations. |
| **Multilingual / Multi-Script Blindness** | Research appears in Sanskrit (Devanagari), IAST transliteration, English botanical names (*Withania somnifera*), and regional Indian languages. Lexical engines match exact-language tokens and miss cross-script copying. |
| **Cross-Lingual Paraphrasing** | Sanskrit/Hindi theses from Indian repositories (ITRA Jamnagar, BHU, AIIA) are translated into English and resubmitted as original clinical studies. Word-for-word engines catch none of this. |
| **Database Gaps** | Major services index Elsevier/Springer/PubMed but lack deep coverage of AYUSH journals (*AYU*, *JAIM*, *IJAM*) and classical databases (TKDL, DHARA). |

**Bottom line:** A journal editor running an Ayurvedic manuscript through a generic tool gets a false-positive plagiarism rate of 60%–80%, making the score meaningless and forcing authors to reword ancient shlokas into awkward paraphrases just to pass.

---

## 2. Target Users

1. **AYUSH Journal Editors & Peer Reviewers** (*AYU Journal*, *Journal of Ayurveda and Integrative Medicine*, *IJAM*) — Need a fast pre-review filter that separates legitimate classical citations from actual research fraud.
2. **Post-Graduate & PhD Committees** at Ayurvedic Universities (AIIA New Delhi, BHU, ITRA Jamnagar, NIA Jaipur) — Evaluating postgraduate dissertations and clinical trial reports.
3. **ICMR-AYUSH Grant Evaluators** — Checking grant proposals for prior-art duplication and unoriginal methodology.

---

## 3. Core Features (v1 Scope)

| Feature | Description |
|---|---|
| **F1 — Dual Input** | Raw text paste, article URL (auto-fetch & clean), or file upload (.pdf/.docx/.txt accepted via Streamlit uploader logic). |
| **F2 — Canonical Masking Engine** | Internal dictionary of ~5,000 classical *Samhita* shlokas, *Ayurvedic Pharmacopoeia of India* recipes, and Sanskrit botanical names. Matches are tagged **"Canonical Reference"** and excluded from the plagiarism penalty. |
| **F3 — Hybrid Similarity Search** | Sparse BM25-style lexical matching + dense multilingual vector similarity (English/Hindi/Sanskrit transliteration-aware) against an indexed corpus of AYUSH journals and classical texts. |
| **F4 — Tri-Color Risk Signal** | Instead of one misleading percentage: **LOW / MEDIUM / HIGH** risk with a transparent composite score broken into *Direct Text Overlap %*, *Paraphrased Similarity %*, and *Canonical Masked %*. |
| **F5 — LLM Explanation Layer** | Human-readable 3-bullet executive summary explaining *why* a paper was flagged, citing matched article IDs and source passages. |

---

## 4. Scope Boundaries (Explicitly Excluded from v1)

1. **OCR of un-digitized palm-leaf manuscripts** — v1 handles modern digitized PDFs, HTML, and text only.
2. **Live crawling of paywalled publishers** — v1 uses a curated open-access AYUSH corpus plus DHARA/TKDL-style classical references.
3. **AI-generated text stylometry (authorship attribution)** — v1 checks text/concept similarity, not generative-AI prose detection.
4. **LMS / CMS plugins (Moodle, Canvas, Turnitin LTI)** — v1 is a standalone web tool; integrations are v2.

---

## 5. Technical Architecture (Demo Stack)

```
User Input (Text / URL / PDF)
        │
        ▼
Input Parser & Preprocessor  →  strips boilerplate, headers, references
        │
        ▼
Canonical Samhita & API Masking Filter  →  removes classical references from penalty pool
        │
        ▼
┌──────────────────────┬──────────────────────┐
│ BM25 Lexical Search  │ Multilingual Embed   │
│ (Exact n-gram match) │ (bge-m3 / e5-large)  │
│                      │ (EN / HI / SA aware) │
└──────────┬───────────┴──────────┬───────────┘
           │                      │
           └──────────┬───────────┘
                      ▼
          Vector / Indexed Corpus (AYUSH + Classical)
                      │
                      ▼
          Composite Scoring Engine
          (Direct% + Paraphrase% − Canonical%)
                      │
                      ▼
          LLM Reasoning / Explanation
                      │
                      ▼
          Interactive UI Dashboard
```

**Tech choices:** Streamlit (UI), Python + FastAPI-style logic (backend), `multilingual-e5-large` / `bge-m3` embeddings (v1 demo uses lightweight Jaccard surrogate), FAISS/Qdrant (vector index), HuggingFace Spaces / Streamlit Cloud (hosting).

---

## 6. Success Metrics

| Metric | v1 Target | Generic Engine Baseline |
|---|---|---|
| False positive rate on classical Samhita text | **< 5%** | 60–80% |
| Cross-lingual paraphrase detection (SA/HI → EN) | **> 85%** | < 15% |
| Analysis latency | **< 8 s** | 15–60 s |
| Editor agreement with AI reasoning | **> 90%** | N/A (no reasoning given) |

---

## 7. Demo URL

**Live prototype:** `https://charaka-check-ai-builder.streamlit.app`

---

## 8. Submission Details

- **Submitted by:** Pardha Saradhi Chandramahanthi  
- **Submitted to:** hey@aigarage.in  
- **Subject line:** AI Builder Assignment - Pardha Saradhi Chandramahanthi  
- **Deadline:** 5 days from receipt of this document  

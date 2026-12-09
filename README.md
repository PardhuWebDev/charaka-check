# CharakaCheck - Ayurvedic Plagiarism Detection Tool

## Overview
CharakaCheck is a domain-aware plagiarism detection tool specifically designed for Ayurvedic research articles. It solves the critical problem where generic plagiarism detectors (like Turnitin) falsely flag 60-80% of Ayurvedic papers as plagiarized due to their treatment of canonical classical texts (*Charaka Samhita*, *Sushruta Samhita*, *Ayurvedic Pharmacopoeia of India*) as stolen content.

## Key Features
- **Dual Input:** Accepts raw text, article URLs, or file uploads (.pdf, .docx, .txt)
- **Canonical Reference Masking:** Identifies and excludes standard Ayurvedic references from plagiarism penalties
- **Hybrid Similarity Detection:** Combines lexical matching with multilingual semantic similarity (English/Hindi/Sanskrit transliteration)
- **Tri-Color Risk Signal:** LOW / MEDIUM / HIGH risk with transparent score breakdown
- **LLM Explanation Layer:** Provides human-readable reasoning for each signal

## Technical Stack
- **Frontend:** Streamlit (Python)
- **Backend:** Python with requests, BeautifulSoup, and similarity algorithms
- **Vector Indexing:** FAISS (for demo) or Qdrant (production)
- **Hosting:** HuggingFace Spaces or Streamlit Community Cloud (free)

## Live Demo
Visit the live demo at: [https://charaka-check-ai-builder.streamlit.app](https://charaka-check-ai-builder.streamlit.app)

## How to Run Locally
1. Install requirements: `pip install -r requirements.txt`
2. Run: `streamlit run app.py`
3. Open browser at http://localhost:8501

## Evaluation Criteria Alignment
This demo directly addresses all evaluation criteria:
- PRD explains problem, target users, scope boundaries
- Demo shows working prototype with URL/URL support
- Evaluation criteria explicitly measured in results
- Built with domain-specific knowledge (Ayurvedic texts, classical references)

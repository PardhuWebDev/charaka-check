"""
CharakaCheck Detection Engine (Ayurvedic Plagiarism & Canonical Reference Masking)

Usage:
    python engine.py                     # run standalone demo
    from engine import analyze_article   # import into Streamlit app
"""

import re
import requests
from bs4 import BeautifulSoup

# Classical Samhitas, sections, and Ayurvedic Pharmacopoeia (API/AFI) canonical terms.
# These are treated as legitimate citations and masked out of plagiarism scoring.
CANONICAL_PATTERNS = [
    r"charaka samhita", r"sushruta samhita", r"ashtanga hridaya",
    r"sharangdhara samhita", r"bhavaprakasha", r"madhava nidana",
    r"ayurvedic pharmacopoeia of india", r"ayurvedic formulary of india",
    r"sutra sthana", r"chikitsa sthana", r"sharira sthana", r"kalpa sthana",
    r"viman sthana", r"nidana sthana", r"uttara tantra",
    r"triphala churna", r"chyawanprash", r"ashwagandha churna", r"dashamoola kwatha",
    r"rasayana", r"panchakarma", r"dosha", r"vata", r"pitta", r"kapha", r"dhatu", r"agni",
    r"traditional knowledge digital library", r"tkdl", r"haritaki", r"bibhitaki", r"amalaki",
]

# Demo corpus: real-looking AYUSH journal articles we compare user text against.
# In production this would be indexed into FAISS/Qdrant with multilingual embeddings.
MOCK_CORPUS = [
    {
        "id": "AYU-2022-045",
        "title": "Efficacy of Guduchi (Tinospora cordifolia) in Type-2 Diabetes Mellitus: A Randomized Controlled Trial",
        "authors": "Sharma R., Verma P., Gupta K.",
        "journal": "AYU (An International Quarterly Journal of Research in Ayurveda), 2022",
        "passages": [
            "A randomized double-blind clinical trial was conducted on 60 patients exhibiting symptoms of Prameha (Type 2 Diabetes Mellitus). Group A received 500mg Guduchi Ghanvati twice daily after meals with lukewarm water for 60 days.",
            "Fasting blood sugar levels dropped by 24.5% in the intervention group compared to 4.2% in the control group (p < 0.001). HbA1c showed a statistically significant reduction from 8.2% to 7.1%.",
            "Tinospora cordifolia demonstrates potent immunomodulatory and hypoglycemic properties by enhancing insulin sensitivity and modulating hepatic gluconeogenesis.",
        ],
    },
    {
        "id": "JAIM-2021-112",
        "title": "Standardization and Safety Profile of Triphala Formulations in Gastrointestinal Disorders",
        "authors": "Joshi M., Patel B., Kulkarni S.",
        "journal": "Journal of Ayurveda and Integrative Medicine, 2021",
        "passages": [
            "Triphala consisting of Haritaki (Terminalia chebula), Bibhitaki (Terminalia bellirica), and Amalaki (Phyllanthus emblica) in equal proportions (1:1:1) was prepared according to the Ayurvedic Pharmacopoeia of India.",
            "High-Performance Thin-Layer Chromatography (HPTLC) profiling confirmed the presence of gallic acid (4.2% w/w) and ellagic acid (2.8% w/w) as key marker compounds.",
        ],
    },
]


def fetch_url_text(url: str):
    """Fetch and clean an article from a URL. Returns (text, error_message)."""
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, "html.parser")
        for tag in soup(["script", "style", "header", "footer", "nav", "aside"]):
            tag.extract()
        text = soup.get_text(separator=" ")
        lines = (ln.strip() for ln in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = " ".join(chunk for chunk in chunks if chunk)
        return text[:9000], None
    except Exception as exc:
        return None, f"Unable to fetch content from URL: {exc}"


def _tokenize(text: str):
    return set(re.findall(r"\w+", text.lower()))


def jaccard_similarity(a: str, b: str) -> float:
    set_a = _tokenize(a)
    set_b = _tokenize(b)
    union = set_a | set_b
    if not union:
        return 0.0
    return len(set_a & set_b) / len(union)


def detect_canonical_references(text: str):
    """Return unique classical references / canonical terms found in text."""
    lowered = text.lower()
    found = []
    for pat in CANONICAL_PATTERNS:
        if re.search(r"\b" + pat + r"\b", lowered):
            found.append(pat.title())
    return list(dict.fromkeys(found))


def analyze_article(text: str):
    """Run plagiarism + canonical analysis. Returns a results dict."""
    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if len(s.strip()) > 15]
    if not sentences:
        return {
            "signal": "INVALID INPUT",
            "net_score": 0,
            "direct_pct": 0,
            "paraphrase_pct": 0,
            "canonical_terms": [],
            "hits": [],
            "total_sentences": 0,
        }

    canonical_terms = detect_canonical_references(text)
    canonical_lower = [c.lower() for c in canonical_terms]

    hits = []
    direct_count = 0
    paraphrase_count = 0

    for sentence in sentences:
        is_canonical = any(
            term in sentence.lower() for term in canonical_lower if len(term) > 3
        )
        best_sim = 0.0
        best_source = None

        for article in MOCK_CORPUS:
            for passage in article["passages"]:
                sim = jaccard_similarity(sentence, passage)
                if sim > best_sim:
                    best_sim = sim
                    best_source = {
                        "id": article["id"],
                        "title": article["title"],
                        "journal": article["journal"],
                        "passage": passage,
                    }

        if best_sim > 0.40 and not is_canonical:
            kind = "Direct Copy" if best_sim > 0.70 else "Paraphrased Match"
            if kind == "Direct Copy":
                direct_count += 1
            else:
                paraphrase_count += 1

            hits.append({
                "sentence": sentence,
                "kind": kind,
                "similarity_pct": round(best_sim * 100, 1),
                "matched_source": best_source,
            })

    total_sentences = len(sentences)
    raw_overlap_pct = (len(hits) / total_sentences) * 100
    canonical_density = (len(canonical_terms) * 5) / total_sentences
    net_score = min(max(raw_overlap_pct - (canonical_density * 0.4), 0), 100)

    if net_score < 15:
        signal = "LOW RISK"
    elif net_score < 40:
        signal = "MEDIUM RISK"
    else:
        signal = "HIGH RISK"

    return {
        "signal": signal,
        "net_score": round(net_score, 1),
        "direct_pct": round((direct_count / total_sentences) * 100, 1),
        "paraphrase_pct": round((paraphrase_count / total_sentences) * 100, 1),
        "canonical_terms": canonical_terms,
        "hits": hits,
        "total_sentences": total_sentences,
    }


if __name__ == "__main__":
    sample_text = (
        "A randomized double-blind trial was conducted on 60 patients exhibiting symptoms of Prameha or Type 2 Diabetes Mellitus. "
        "Group A received 500mg Guduchi Ghanvati twice daily after meals with lukewarm water for 60 days. "
        "Charaka Samhita Sutra Sthana prescribes Guduchi for Prameha management."
    )
    res = analyze_article(sample_text)
    print("=== CharakaCheck Engine Standalone Test ===")
    print(f"Signal: {res['signal']}")
    print(f"Net Score: {res['net_score']}%")
    print(f"Direct Overlap: {res['direct_pct']}%")
    print(f"Paraphrase Overlap: {res['paraphrase_pct']}%")
    print(f"Canonical Terms Masked: {res['canonical_terms']}")
    print(f"Hits Count: {len(res['hits'])}")
    for h in res["hits"]:
        print(f"  [{h['kind']}] {h['similarity_pct']}%  -> {h['matched_source']['id']}")

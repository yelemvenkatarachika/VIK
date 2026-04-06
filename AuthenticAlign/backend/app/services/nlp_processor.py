import spacy
from sklearn.feature_extraction.text import TfidfVectorizer

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    import spacy.cli
    spacy.cli.download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

def clean_text(text: str) -> str:
    """Lemmatizes and cleans text to remove stopwords and punctuation."""
    doc = nlp(text.lower())
    lemmas = [token.lemma_ for token in doc if not token.is_stop and not token.is_punct and token.text.strip()]
    return " ".join(lemmas)

def get_sentences(text: str) -> list:
    """Splits text into meaningful sentences."""
    doc = nlp(text)
    return [sent.text.strip() for sent in doc.sents if len(sent.text.strip()) > 5]

def extract_keywords_from_jd(jd_text: str, top_n=20) -> list:
    """
    Extracts top keywords (ATS keywords) from Job Description 
    using TF-IDF across sentences.
    """
    sentences = get_sentences(jd_text)
    if not sentences:
        return []
        
    vectorizer = TfidfVectorizer(stop_words='english', ngram_range=(1,2))
    X = vectorizer.fit_transform(sentences)
    scores = X.sum(axis=0).A1
    feature_names = vectorizer.get_feature_names_out()
    
    sorted_items = sorted(zip(feature_names, scores), key=lambda x: x[1], reverse=True)
    # Return the clean keyword strings
    return [item[0] for item in sorted_items[:top_n]]

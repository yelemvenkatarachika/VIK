from .nlp_processor import extract_keywords_from_jd, clean_text, nlp
from .db_chroma import setup_chromadb, query_chromadb
import uuid

def detect_skills_in_resume(resume_text: str, keywords: list) -> dict:
    # We clean the resume once
    cleaned_resume = clean_text(resume_text)
    
    found = []
    missing = []
    for kw in keywords:
        # Check if lemmatized keyword is in lemmatized resume
        if kw in cleaned_resume:
            found.append(kw)
        else:
            missing.append(kw)
    return {"found": found, "missing": missing}

def analyze_resume_alignment(resume_text: str, jd_text: str):
    # 1. ATS Keyword Matching (TF-IDF)
    jd_keywords = extract_keywords_from_jd(jd_text, top_n=20)
    keyword_analysis = detect_skills_in_resume(resume_text, jd_keywords)
    
    # 2. Semantic Matching Parsing
    # Naive split for resume bullets (filter empty/short)
    raw_bullets = [line.strip() for line in resume_text.split('\n') if len(line.strip()) > 20]
    
    # Extract JD sentences
    jd_doc = nlp(jd_text)
    jd_sentences = [sent.text.strip() for sent in jd_doc.sents if len(sent.text.strip()) > 10]
    if not jd_sentences:
        jd_sentences = [jd_text.strip()]
        
    # 3. Setup ChromaDB for Semantic Search (SBERT embeddings)
    session_id = f"jd_analysis_{uuid.uuid4().hex[:8]}"
    setup_chromadb(session_id, jd_sentences)
    
    low_alignment = []
    total_score = 0
    valid_bullets_count = len(raw_bullets)
    
    if valid_bullets_count > 0:
        db_results = query_chromadb(session_id, raw_bullets, n_results=1)
        distances = db_results['distances']
        
        for i, dist_list in enumerate(distances):
            if dist_list:
                # With hnsw:space = cosine, distance = 1 - cosine_similarity
                distance = dist_list[0]
                similarity = max(0, 1 - distance)
                total_score += similarity
                
                # Rule-based gap logic: If < 0.3 semantic similarity, we flag it
                if similarity < 0.3:
                    low_alignment.append({
                        "bullet": raw_bullets[i],
                        "similarity_score": similarity
                    })
    
    # 4. Synthesize Final Metrics
    overall_match_percentage = (total_score / valid_bullets_count * 100) if valid_bullets_count > 0 else 0
    ats_keyword_match_percentage = (len(keyword_analysis["found"]) / len(jd_keywords) * 100) if jd_keywords else 100.0
    
    return {
        "job_title": "Target Role",
        "overall_match_percentage": overall_match_percentage,
        "ats_keyword_match_percentage": ats_keyword_match_percentage,
        "gap_analysis": {
            "missing_skills": keyword_analysis["missing"],
            "underrepresented_skills": [], # Extendable logic
            "low_alignment_bullets": low_alignment
        },
        "recommendations": [
            "Review flagged bullets (low alignment) to clearly demonstrate required JD outcomes, IF you possess the experience.",
            "Naturally incorporate missing ATS keywords to pass automated screening filters.",
            "Ensure that achievements are quantified metrics rather than generic responsibilities."
        ]
    }

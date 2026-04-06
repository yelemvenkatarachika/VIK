import streamlit as st
import requests
import pandas as pd

# Hardcoded backend URL due to localhost deploy 
BACKEND_URL = "http://localhost:8000/api/v1"

st.set_page_config(page_title="AuthenticAlign Evaluation", page_icon="📝", layout="wide")

st.title("🛡️ AuthenticAlign")
st.subheader("Integrity-First Resume Optimization & Diagnostic Engine")

st.markdown("""
**AuthenticAlign** diagnoses formatting, semantic gaps, and missing skills. 
We strictly adhere to a zero-generation policy: No hallucinating skills, no automated content generation. 
*Only authentic evaluation.* 
""")

col1, col2 = st.columns([1, 1])

with col1:
    st.header("1. Upload Resume")
    resume_file = st.file_uploader("Must be PDF or DOCX", type=["pdf", "docx"])

with col2:
    st.header("2. Job Description")
    jd_input = st.text_area("Paste text here", height=200)

if st.button("Diagnose Document", type="primary", use_container_width=True):
    if resume_file and jd_input.strip():
        with st.spinner("🤖 Scanning syntax, comparing semantic representations (SBERT), and modeling gaps..."):
            try:
                # Construct file object
                files = {"file": (resume_file.name, resume_file.getvalue(), resume_file.type)}
                data = {"jd_text": jd_input}
                
                # Make POST req
                response = requests.post(f"{BACKEND_URL}/analyze", files=files, data=data)
                
                if response.status_code == 200:
                    result = response.json()
                    
                    st.success("Analysis Complete!")
                    
                    st.divider()
                    st.header("📊 Core Metrics")
                    m1, m2 = st.columns(2)
                    m1.metric("Overall Semantic Match", f"{result['overall_match_percentage']:.1f}%")
                    m2.metric("ATS Keyword Match", f"{result['ats_keyword_match_percentage']:.1f}%")
                    
                    st.divider()
                    
                    st.header("🔍 Skill Gap Analysis")
                    missing = result["gap_analysis"]["missing_skills"]
                    if missing:
                        st.warning(f"**Missing Critical Keywords:** {', '.join(missing)}")
                    else:
                        st.success("✅ Excellent! Minimal keyword gaps detected.")
                    
                    st.divider()
                    
                    st.header("⚠️ Low Alignment Bullets (< 30% Similar)")
                    low_bullets = result["gap_analysis"]["low_alignment_bullets"]
                    
                    if low_bullets:
                        df = pd.DataFrame(low_bullets)
                        df['similarity_score'] = (df['similarity_score'] * 100).round(1).astype(str) + '%'
                        df = df.rename(columns={"bullet": "Resume Bullet", "similarity_score": "Score"})
                        st.table(df)
                    else:
                        st.info("✅ All resume bullets semantically map well to the core Job Description themes.")
                        
                    st.divider()
                    
                    st.header("💡 Actionable Recommendations")
                    for rec in result["recommendations"]:
                        st.markdown(f"- {rec}")
                        
                else:
                    st.error(f"Backend Server Error: {response.text}")
                    
            except Exception as e:
                st.error(f"Unable to connect to model backend. Please ensure the FastAPI server is running on :8000. Error details: {str(e)}")
    else:
        st.error("Please provide both the Resume File and the Job Description to proceed.")

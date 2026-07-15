import tempfile     # want to make temporary files
import streamlit as st  #Streamlit use karna hai

from parser import (
    load_resume_text,
    parse_resume
)

from matcher import (
    match_resume_to_jd,
    generate_resume_suggestions
)

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

st.title("📄 AI Resume Analyzer")
st.write("Upload your resume and compare it with a Job Description.")

# ==========================
# Resume Upload
# ==========================

uploaded_file = st.file_uploader(
    "Upload Resume (PDF)",
    type=["pdf"]
)

# ==========================
# Job Description
# ==========================

job_description = st.text_area(
    "Paste Job Description",
    height=250,
    placeholder="Paste the complete Job Description here..."
)

# ==========================
# Analyze Button
# ==========================

analyze_button = st.button(
    "🚀 Analyze Resume",
    use_container_width=True
)

# ==========================
# AI Processing
# ==========================

if analyze_button:

    if uploaded_file is None:
        st.error("Please upload a resume.")
        st.stop()

    if not job_description.strip():
        st.error("Please paste a Job Description.")
        st.stop()

    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf"
    ) as tmp_file:

        tmp_file.write(uploaded_file.read())
        pdf_path = tmp_file.name

    with st.spinner("🤖 AI is analyzing your resume..."):

        resume_text = load_resume_text(pdf_path)

        resume = parse_resume(resume_text)

        result = match_resume_to_jd(
            resume,
            job_description
        )

        suggestions = generate_resume_suggestions(
            resume,
            job_description
        )

    st.success("✅ Resume Analysis Completed!")

    # ==========================
    # Candidate Information
    # ==========================

    st.header("👤 Candidate Information")

    col1, col2 = st.columns(2)

    with col1:
        st.write("### Name")
        st.info(resume.name)

        st.write("### Email")
        st.info(resume.email)

    with col2:
        st.write("### Phone")
        st.info(resume.phone)

    # ==========================
    # Match Score
    # ==========================

    st.header("🎯 Match Score")

    st.metric(
        label="Overall Resume Match",
        value=f"{result.match_score}%"
    )

    # ==========================
    # Skills
    # ==========================

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("✅ Matched Skills")

        if result.matched_skills:
            for skill in result.matched_skills:
                st.success(skill)
        else:
            st.info("No matched skills found.")

    with col2:

        st.subheader("❌ Missing Skills")

        if result.missing_skills:
            for skill in result.missing_skills:
                st.error(skill)
        else:
            st.info("No missing skills.")

    # ==========================
    # Strengths
    # ==========================

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("💪 Strengths")

        if result.strengths:
            for strength in result.strengths:
                st.success(strength)
        else:
            st.info("No strengths identified.")

    with col2:

        st.subheader("⚠️ Gaps")

        if result.gaps:
            for gap in result.gaps:
                st.warning(gap)
        else:
            st.info("No gaps identified.")

    # ==========================
    # Summary
    # ==========================

    st.header("📋 AI Summary")

    st.info(result.summary)

    # ==========================
    # Resume Suggestions
    # ==========================

    st.header("💡 AI Resume Improvement Suggestions")

    if suggestions.suggestions:

        for suggestion in suggestions.suggestions:
            st.success(suggestion)

    else:
        st.info("No suggestions generated.")
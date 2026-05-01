import streamlit as st
import requests

# Page config
st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")

# Custom styling (makes it look less "default Streamlit")
st.markdown("""
    <style>
        .main {
            background-color: #0f172a;
            color: white;
        }
        .stButton>button {
            background-color: #2563eb;
            color: white;
            border-radius: 8px;
            height: 50px;
            width: 200px;
            font-size: 16px;
        }
    </style>
""", unsafe_allow_html=True)

# Title
st.title("📄 AI Resume Analyzer")
st.write("Upload your resume and compare it with a job description.")

# Layout (2 columns)
col1, col2 = st.columns(2)

with col1:
    uploaded_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])

with col2:
    job_description = st.text_area("Paste Job Description", height=200)

# Button
analyze_btn = st.button("Analyze Resume")


#🔗 STEP 4: Connect to FastAPI Backend
if analyze_btn:
    if uploaded_file is None or job_description.strip() == "":
        st.warning("Please upload resume and enter job description.")
    else:
        with st.spinner("Analyzing... 🤖"):
            
            # Step 1: Upload Resume
            files = {"file": uploaded_file.getvalue()}
            upload_response = requests.post(
                "http://127.0.0.1:8000/upload-resume/",
                files={"file": uploaded_file}
            )

            if upload_response.status_code != 200:
                st.error("Error uploading resume")
            else:
                resume_text = upload_response.json().get("preview", "")

                # Step 2: AI Analysis
                response = requests.post(
                    "http://127.0.0.1:8000/ai-analyze/",
                    params={
                        "resume": resume_text,
                        "job": job_description
                    }
                )

                if response.status_code != 200:
                    st.error("Error analyzing resume")
                else:
                    result = response.json()
                    st.write(result)

                    #📊 STEP 5: Display Results (Clean + Structured)

                    st.success("Analysis Complete ✅")

                    # Match %
                    st.subheader("📊 Match Percentage")
                    st.metric(label="Score", value=result.get("match_percentage", "N/A"))

                    # Missing Skills
                    st.subheader("❌ Missing Skills")
                    missing = result.get("missing_skills", [])
                    if missing:
                        for skill in missing:
                            st.markdown(f"✅ {skill}")
                    else:
                        st.write("No major skills missing 🎉")

                    # Suggestions
                    st.subheader("💡 Suggestions")
                    suggestions = result.get("suggestions", [])
                    for s in suggestions:
                        st.write(f"- {s}")

                    # Improved Resume
                    st.subheader("✨ Improved Resume")
                    st.text_area("", result.get("improved_resume", ""), height=250)

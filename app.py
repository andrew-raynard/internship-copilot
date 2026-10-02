import streamlit as st

from src.extractor import extract_job


st.title("Internship Copilot")

st.write(
    "Paste an internship job description and I'll extract "
    "the important information."
)

job_description = st.text_area(
    "Job Description",
    height=300
)

if st.button("Analyse Job"):

    if not job_description:
        st.warning("Please paste a job description.")

    else:
        with st.spinner("Analysing job..."):

            try:
                job = extract_job(job_description)

                st.subheader("Job Details")

                st.write("**Company:**", job.company or "Not specified")
                st.write("**Role:**", job.role or "Not specified")
                st.write("**Location:**", job.location or "Not specified")
                st.write("**Deadline:**", job.deadline or "Not specified")

                st.write("**Skills:**")

                if job.skills:
                    for skill in job.skills:
                        st.write(f"- {skill}")
                else:
                    st.write("Not specified")

            except Exception as e:
                st.error(f"Something went wrong: {e}")
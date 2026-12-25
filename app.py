import streamlit as st

from src.extractor import extract_job
from src.storage import load_saved_internships, save_internship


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

    # Kept in session state because Streamlit reruns this file on every click.
    st.session_state["job"] = None

    if not job_description:
        st.warning("Please paste a job description.")

    else:
        with st.spinner("Analysing job..."):

            try:
                st.session_state["job"] = extract_job(job_description)

            except Exception as e:
                st.error(f"Something went wrong: {e}")

job = st.session_state.get("job")

if job:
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

    if st.button("Save to List"):

        try:
            save_internship(job)
            st.success("Saved to list.")

        except Exception as e:
            st.error(f"Couldn't save this internship: {e}")

st.subheader("Saved Internships")

try:
    saved = load_saved_internships()

    if not saved:
        st.write("No saved internships")

    for item in reversed(saved):
        st.write("**Company:**", item.company or "N/A")
        st.write("**Role:**", item.role or "N/A")
        st.write("**Location:**", item.location or "N/A")
        st.write("**Deadline:**", item.deadline or "N/A")
        st.write("**Skills:**", ", ".join(item.skills) or "N/A")
        st.divider()

except Exception as e:
    st.error(f"Couldn't open your saved internships: {e}")

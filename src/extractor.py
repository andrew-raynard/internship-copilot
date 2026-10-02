import os

from dotenv import load_dotenv
from google import genai

from src.models import JobPosting


load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def extract_job(job_description: str) -> JobPosting:

    prompt = f"""
    Extract information from the internship job description below.

    Rules:
    - Only use information explicitly stated in the job description.
    - Do not guess missing information.
    - If company, role, location, or deadline is not stated,
      return null for that field.
    - For skills, return only skills or competencies explicitly
      mentioned in the job description.

    JOB DESCRIPTION:
    {job_description}
    """

    interaction = client.interactions.create(
        model="gemini-3.8-flash",
        input=prompt,
        response_format={
            "type": "text",
            "mime_type": "application/json",
            "schema": JobPosting.model_json_schema(),
        },
    )

    return JobPosting.model_validate_json(
        interaction.output_text
    )

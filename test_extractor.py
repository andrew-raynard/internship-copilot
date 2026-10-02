from src.extractor import extract_job


job_description = """
IPOS International invites motivated students to join as a
Software Engineering Intern in Singapore.

You will contribute to building and enhancing a public-facing
platform, applying secure coding practices, and supporting API
integration and data tasks.

The role offers hands-on experience across development, testing,
CI/CD, cloud deployments, and cybersecurity awareness, working
with product managers and engineers in an agile setting.
"""


print("Extracting job...")

job = extract_job(job_description)

print("Done!")
print(job)
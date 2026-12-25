import os
from pathlib import Path

from pydantic import TypeAdapter

from src.models import JobPosting


FILE = Path(__file__).parent.parent / "saved_internships.json"

saved_list = TypeAdapter(list[JobPosting])


def load_saved_internships() -> list[JobPosting]:
    """Return the saved internships, oldest first. Raises an error if the file is damaged."""
    if not FILE.exists():
        return []

    return saved_list.validate_json(FILE.read_bytes())


def save_internship(job: JobPosting) -> None:
    # If the file can't be read, this stops here, so the old list is never overwritten.
    jobs = load_saved_internships() + [job]

    # Write a new file first, then swap it in, so a failed save can't damage the old one.
    new_file = FILE.with_suffix(".tmp")
    new_file.write_bytes(saved_list.dump_json(jobs, indent=2))
    os.replace(new_file, FILE)

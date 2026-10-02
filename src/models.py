from pydantic import BaseModel


class JobPosting(BaseModel):
    company: str | None
    role: str | None
    location: str | None
    deadline: str | None
    skills: list[str]
    
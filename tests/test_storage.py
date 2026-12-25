import os

import pytest

from src import storage
from src.models import JobPosting


def job(company):
    return JobPosting(company=company, role="Intern", location=None, deadline=None, skills=["Python"])


@pytest.fixture(autouse=True)
def file(monkeypatch, tmp_path):
    """Use a temporary file, never the real saved list."""
    path = tmp_path / "saved_internships.json"
    monkeypatch.setattr(storage, "FILE", path)
    return path


def test_nothing_saved_yet():
    assert storage.load_saved_internships() == []


def test_saved_internships_can_be_read_back():
    storage.save_internship(job("Acme"))
    storage.save_internship(job("Café 株式会社"))
    assert storage.load_saved_internships() == [job("Acme"), job("Café 株式会社")]


def test_failed_save_keeps_the_old_list(monkeypatch):
    storage.save_internship(job("Acme"))

    def fail(*args):
        raise OSError("disk full")

    monkeypatch.setattr(os, "replace", fail)
    with pytest.raises(OSError):
        storage.save_internship(job("Globex"))
    assert storage.load_saved_internships() == [job("Acme")]


def test_damaged_file_is_never_overwritten(file):
    damaged = '[{"company": "Acme"'
    file.write_text(damaged)
    with pytest.raises(ValueError):
        storage.save_internship(job("Globex"))
    assert file.read_text() == damaged

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src import extractor, storage
from src.models import JobPosting


APP = str(Path(__file__).parent.parent / "app.py")

ACME = JobPosting(company="Acme", role="Dev Intern", location="Singapore", deadline="1 March", skills=["Python", "SQL"])
GLOBEX = JobPosting(company="Globex", role="Data Intern", location="Remote", deadline="2 March", skills=["R"])
EMPTY = JobPosting(company=None, role=None, location=None, deadline=None, skills=[])


@pytest.fixture(autouse=True)
def file(monkeypatch, tmp_path):
    """Use a temporary file, never the real saved list."""
    path = tmp_path / "saved_internships.json"
    monkeypatch.setattr(storage, "FILE", path)
    return path


def open_app():
    return AppTest.from_file(APP, default_timeout=30).run()


def click(app, label):
    [button] = [button for button in app.button if button.label == label]
    button.click().run()


def analyse(monkeypatch, app, job):
    """Analyse a posting with a fake in place of Gemini."""
    monkeypatch.setattr(extractor, "extract_job", lambda description: job)
    app.text_area[0].input("a posting").run()
    click(app, "Analyse Job")


def saved_section(app):
    """Return the text shown under the Saved Internships heading."""
    texts = [element.value for element in app.main if element.type in ("subheader", "markdown")]
    return texts[texts.index("Saved Internships") + 1:]


def test_save_button_shows_only_with_an_analysed_posting(monkeypatch):
    app = open_app()
    assert "Save to List" not in [button.label for button in app.button]
    analyse(monkeypatch, app, ACME)
    assert "Save to List" in [button.label for button in app.button]


def test_saving_adds_every_detail_to_the_list(monkeypatch):
    app = open_app()
    analyse(monkeypatch, app, ACME)
    assert saved_section(app) == ["No saved internships"]
    click(app, "Save to List")
    assert saved_section(app) == [
        "**Company:** Acme",
        "**Role:** Dev Intern",
        "**Location:** Singapore",
        "**Deadline:** 1 March",
        "**Skills:** Python, SQL",
    ]
    assert not app.exception


def test_newest_is_first_and_the_list_survives_reopening(monkeypatch):
    app = open_app()
    for job in [ACME, GLOBEX]:
        analyse(monkeypatch, app, job)
        click(app, "Save to List")
    reopened = open_app()
    companies = [text for text in saved_section(reopened) if text.startswith("**Company:**")]
    assert companies == ["**Company:** Globex", "**Company:** Acme"]


def test_missing_details_show_as_not_available(monkeypatch):
    app = open_app()
    analyse(monkeypatch, app, EMPTY)
    click(app, "Save to List")
    assert [text.split(":** ")[1] for text in saved_section(app)] == ["N/A"] * 5


def test_failed_save_shows_an_error_and_keeps_the_list(monkeypatch):
    storage.save_internship(ACME)
    app = open_app()
    analyse(monkeypatch, app, GLOBEX)

    def fail(*args):
        raise OSError("disk full")

    monkeypatch.setattr(storage.os, "replace", fail)
    click(app, "Save to List")
    assert "disk full" in app.error[0].value
    assert "**Company:** Acme" in saved_section(app)
    assert "**Company:** Globex" not in saved_section(app)


def test_damaged_file_shows_errors_and_is_left_alone(monkeypatch, file):
    file.write_text("not json")
    app = open_app()
    assert "Couldn't open your saved internships" in app.error[0].value
    assert saved_section(app) == []
    analyse(monkeypatch, app, ACME)
    click(app, "Save to List")
    assert "Couldn't save this internship" in app.error[0].value
    assert file.read_text() == "not json"

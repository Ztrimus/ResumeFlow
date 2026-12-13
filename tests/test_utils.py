from pathlib import Path

from zlm.utils.latex_ops import escape_for_latex
from zlm.utils.utils import clean_string, job_doc_name, key_value_chunking


def test_clean_string_removes_spaces_and_punctuation():
    assert clean_string("Acme Corp.") == "AcmeCorp"


def test_job_doc_name_creates_company_directory(tmp_path):
    job = {"company_name": "Acme Corp", "job_title": "ML Engineer"}

    path = job_doc_name(job, str(tmp_path), "resume")

    assert Path(path).name == "AcmeCorp_MlEngineer_resume.json"
    assert (tmp_path / "AcmeCorp").is_dir()


def test_key_value_chunking_flattens_nested_values():
    data = {
        "name": "Ada",
        "skills": ["Python", "SQL"],
        "media": {"github": "https://github.com/ada"},
    }

    chunks = key_value_chunking(data)

    assert "name: Ada" in chunks
    assert "skills_0: Python" in chunks
    assert "media.github: https://github.com/ada" in chunks


def test_escape_for_latex_handles_nested_values():
    escaped = escape_for_latex({"skills": ["R&D_100%"]})

    assert escaped == {"skills": [r"R\&D\_100\%"]}

import pytest
from pydantic import ValidationError

from zlm.schemas.job_details_schema import JobDetails, KeywordTiers
from zlm.schemas.sections_schemas import Experience, Experiences

JOB_DETAILS = {
    "job_title": "Machine Learning Engineer",
    "job_purpose": "Build and ship ML models.",
    "keywords": ["Python", "PyTorch"],
    "keyword_tiers": KeywordTiers(
        tier1_must_have=["Python", "PyTorch"],
        tier2_high_priority=["communication"],
        tier3_bonus=["startup"],
    ),
    "job_duties_and_responsibilities": ["Train and evaluate models."],
    "required_qualifications": ["3+ years of experience."],
    "preferred_qualifications": ["AWS"],
    "company_name": "Acme",
    "company_details": "Early-stage startup.",
}


def test_job_details_keeps_keyword_tiers():
    details = JobDetails(**JOB_DETAILS)

    assert details.keyword_tiers.tier1_must_have == ["Python", "PyTorch"]


def test_job_details_requires_keyword_tiers():
    payload = {key: value for key, value in JOB_DETAILS.items() if key != "keyword_tiers"}

    with pytest.raises(ValidationError):
        JobDetails(**payload)


def test_experiences_round_trip():
    experience = Experience(
        role="ML Engineer",
        company="Acme",
        location="Remote",
        from_date="Jan 2022",
        to_date="Present",
        description=["Built a recommendation service."],
    )

    result = Experiences(work_experience=[experience])

    assert result.work_experience[0].company == "Acme"

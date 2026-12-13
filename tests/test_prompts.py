from zlm.prompts.resume_prompt import JOB_DETAILS_EXTRACTOR
from zlm.prompts.sections_prompt import EXPERIENCE


def test_experience_prompt_injects_section_and_job_data():
    rendered = EXPERIENCE.format(
        section_data='{"role": "ML Engineer"}',
        job_description='{"job_title": "Machine Learning Engineer"}',
    )

    assert '{"role": "ML Engineer"}' in rendered
    assert '{"job_title": "Machine Learning Engineer"}' in rendered
    assert "keyword_tiers" in rendered


def test_job_details_prompt_asks_for_keyword_tiers():
    rendered = JOB_DETAILS_EXTRACTOR.format(job_description="Python role")

    assert "Python role" in rendered
    assert "tier1_must_have" in rendered

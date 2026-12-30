"""Optional Streamlit input for the daily US job feed."""

import httpx
import streamlit as st


def search_jobs(title):
    response = httpx.get(
        "https://api.thejobsapi.com/v1/demo/jobs",
        params={"title": title, "limit": 10},
        timeout=8,
    )
    response.raise_for_status()
    payload = response.json()
    if not isinstance(payload, dict) or not isinstance(payload.get("jobs"), list):
        raise ValueError("Unexpected jobs response")
    return [
        job for job in payload["jobs"]
        if isinstance(job, dict) and all(
            isinstance(job.get(field), str) and job[field].strip()
            for field in ("title", "organization", "description_text")
        )
    ]


def select_job_description():
    st.caption("See up to 10 matches from the free daily US feed by The [Jobs API](https://thejobsapi.com/). Only the title search is sent to the feed.")
    with st.form("job_search"):
        title = st.text_input("Job title", placeholder="Software engineer").strip()
        submitted = st.form_submit_button("Find jobs")

    if submitted:
        st.session_state.pop("feed_jobs", None)
        st.session_state.pop("feed_selection", None)
        if not title:
            st.info("Enter a job title to search.")
            return ""
        try:
            st.session_state.feed_jobs = search_jobs(title)
        except (httpx.HTTPError, ValueError):
            st.warning("Couldn’t load jobs. Try again or paste a job description.")
            return ""

    jobs = st.session_state.get("feed_jobs")
    if jobs is None:
        return ""
    if not jobs:
        st.info("No descriptions found in today’s feed. Try a broader title.")
        return ""

    index = st.selectbox(
        "Choose a posting", range(len(jobs)), index=None, key="feed_selection",
        format_func=lambda i: f"{i + 1}. {jobs[i]['title']} — {jobs[i]['organization']}",
    )
    if index is None:
        return ""
    job = jobs[index]
    link = job.get("url")
    if isinstance(link, str) and link.startswith("https://"):
        st.link_button("View original posting", link)
    with st.expander("Review job description"):
        st.text(job["description_text"])
    return f"{job['title']} at {job['organization']}\n\n{job['description_text']}"

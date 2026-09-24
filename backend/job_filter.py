def filter_jobs(jobs, selected_role, search_text):
    """
    Filter jobs by job role and/or search text.
    """

    filtered_jobs = jobs.copy()

    # Filter by selected job role
    if selected_role != "All Roles":
        filtered_jobs = filtered_jobs[
            filtered_jobs["job_title"] == selected_role
        ]

    # Filter by search text
    if search_text.strip():
        search_text = search_text.strip().lower()

        filtered_jobs = filtered_jobs[
            filtered_jobs["job_title"].str.lower().str.contains(
                search_text,
                na=False
            )
            |
            filtered_jobs["skills"].str.lower().str.contains(
                search_text,
                na=False
            )
        ]

    return filtered_jobs
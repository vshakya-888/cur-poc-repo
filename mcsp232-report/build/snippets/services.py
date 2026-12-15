"""applications/services.py - apply to a job (Module 6) using the matching engine."""
from __future__ import annotations

from django.db import transaction

from applications.models import Application
from jobs.models import Job
from matching.services import MatchingEngine
from resumes.models import Resume


class ApplicationError(Exception):
    """Business-rule violation; `code` is mapped to an HTTP status by the view."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


@transaction.atomic
def apply_to_job(candidate, job_id: int, resume_id: int, engine: MatchingEngine) -> Application:
    """Create an application and its stored match score.

    Input : candidate (CandidateProfile), job_id, resume_id, engine (MatchingEngine)
    Output: the new Application (status 'applied')
    Raises: ApplicationError('job_not_found' | 'job_closed' | 'duplicate' | 'foreign_resume')
    """
    try:
        job = Job.objects.select_for_update().get(pk=job_id)   # serialise concurrent applies
    except Job.DoesNotExist:
        raise ApplicationError("job_not_found", "This job does not exist.")
    if job.status != Job.Status.OPEN:
        raise ApplicationError("job_closed", "This job is closed.")
    try:
        resume = Resume.objects.get(pk=resume_id, candidate=candidate)
    except Resume.DoesNotExist:
        raise ApplicationError("foreign_resume", "The resume does not belong to you.")
    if Application.objects.filter(job=job, candidate=candidate).exists():
        raise ApplicationError("duplicate", "You have already applied for this job.")
    result = engine.score(resume, job)
    return Application.objects.create(
        job=job, candidate=candidate, resume=resume,
        match_score=result.match_score, semantic_score=result.semantic_score,
        skill_score=result.skill_score, status=Application.Status.APPLIED,
    )

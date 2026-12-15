"""recommendations/services.py (excerpt) - ANN pre-filter of open jobs (Sec. 3.5.10)."""
from django.db import connection, transaction
from pgvector.django import CosineDistance

from jobs.models import Job


def prefilter_jobs(candidate_vector, applied_job_ids, m: int):
    """Return up to m open, not-yet-applied jobs nearest (cosine) to the candidate vector.

    Input : candidate_vector - list/array of 384 floats; applied_job_ids - iterable of ids
    Output: list[Job] ordered by increasing cosine distance
    """
    with transaction.atomic():
        with connection.cursor() as cur:   # make the HNSW search wide enough for LIMIT m
            cur.execute("SELECT set_config('hnsw.ef_search', %s, true)", [str(min(1000, max(40, int(m))))])
        qs = (Job.objects.filter(status=Job.Status.OPEN, embedding__isnull=False)
              .exclude(pk__in=list(applied_job_ids))
              .annotate(distance=CosineDistance("embedding", candidate_vector))
              .order_by("distance")[:m])
        return list(qs)

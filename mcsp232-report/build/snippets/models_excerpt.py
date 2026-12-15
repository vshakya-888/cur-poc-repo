"""jobs/models.py (excerpt) - Job and JobSkill with the constraints of Sec. 3.4.

CheckConstraint(condition=...) requires Django 5.1 or later (Django 5.2 LTS is the target).
"""
from django.db import models
from django.db.models import Q
from pgvector.django import HnswIndex, VectorField


class Job(models.Model):
    class Status(models.TextChoices):
        OPEN = "open"
        CLOSED = "closed"

    job_id = models.AutoField(primary_key=True)
    recruiter = models.ForeignKey("accounts.Recruiter", on_delete=models.PROTECT,
                                  db_column="recruiter_id")
    title = models.CharField(max_length=120)
    description = models.TextField()
    min_experience = models.DecimalField(max_digits=4, decimal_places=1, null=True, blank=True)
    location = models.CharField(max_length=100, blank=True)
    employment_type = models.CharField(max_length=30, null=True, blank=True)
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.OPEN)
    posted_date = models.DateTimeField(auto_now_add=True)
    embedding = VectorField(dimensions=384, null=True, blank=True)

    class Meta:
        db_table = "job"
        constraints = [
            models.CheckConstraint(condition=Q(min_experience__gte=0), name="job_min_exp_nonneg"),
            models.CheckConstraint(condition=Q(status__in=["open", "closed"]), name="job_status_valid"),
            models.CheckConstraint(
                condition=Q(employment_type__in=["full-time", "part-time", "intern"]),   # NULL passes
                name="job_type_valid"),
        ]
        indexes = [
            models.Index(fields=["status"], name="job_status_idx"),
            HnswIndex(name="job_embedding_hnsw", fields=["embedding"], m=16,
                      ef_construction=64, opclasses=["vector_cosine_ops"],
                      condition=Q(status="open")),
        ]


class JobSkill(models.Model):
    job = models.ForeignKey(Job, on_delete=models.CASCADE, db_column="job_id")
    skill = models.ForeignKey("skills.Skill", on_delete=models.PROTECT, db_column="skill_id")
    weight = models.DecimalField(max_digits=3, decimal_places=2)

    class Meta:
        db_table = "job_skill"
        constraints = [
            models.UniqueConstraint(fields=["job", "skill"], name="job_skill_uniq"),
            models.CheckConstraint(condition=Q(weight__gt=0) & Q(weight__lte=1),
                                   name="job_skill_weight_range"),
        ]

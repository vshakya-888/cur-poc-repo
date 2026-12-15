"""accounts/permissions.py - role-based access control for Django REST Framework views."""
from rest_framework.permissions import BasePermission


class HasRole(BasePermission):
    """Allow only authenticated, active users whose `role` equals `required_role`."""

    required_role: str | None = None

    def has_permission(self, request, view) -> bool:
        user = request.user
        return bool(user and user.is_authenticated and user.is_active
                    and user.role == self.required_role)


class IsCandidate(HasRole):
    required_role = "candidate"


class IsRecruiter(HasRole):
    required_role = "recruiter"


class IsAdministrator(HasRole):
    required_role = "admin"


class IsJobOwner(BasePermission):
    """Object-level rule: the object (a Job, or anything with .job) belongs to the recruiter."""

    def has_object_permission(self, request, view, obj) -> bool:
        job = getattr(obj, "job", obj)
        return job.recruiter.user_id == request.user.pk

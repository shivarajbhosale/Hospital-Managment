from rest_framework.permissions import SAFE_METHODS, BasePermission

ADMIN, DOCTOR, RECEPTIONIST = "ADMIN", "DOCTOR", "RECEPTIONIST"
ALL_ROLES = [ADMIN, DOCTOR, RECEPTIONIST]


def get_role(user):
    if not user or not user.is_authenticated:
        return None
    if user.is_superuser:
        return ADMIN
    profile = getattr(user, "profile", None)
    return profile.role if profile else None


class RolePermission(BasePermission):
    """
    Views declare `read_roles` (GET/HEAD/OPTIONS) and `write_roles` (everything else).
    Superusers are treated as ADMIN.
    """

    def has_permission(self, request, view):
        role = get_role(request.user)
        if role is None:
            return False
        key = "read_roles" if request.method in SAFE_METHODS else "write_roles"
        return role in getattr(view, key, ALL_ROLES)

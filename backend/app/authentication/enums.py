"""Authentication enums."""

import enum


class UserRole(str, enum.Enum):
    """Role-based access control roles."""

    ADMIN = "admin"
    ANALYST = "analyst"
    MANAGER = "manager"
    VIEWER = "viewer"

    @classmethod
    def hierarchy(cls) -> dict[str, int]:
        """Role hierarchy for permission checks (higher = more privileges)."""
        return {
            cls.VIEWER.value: 1,
            cls.ANALYST.value: 2,
            cls.MANAGER.value: 3,
            cls.ADMIN.value: 4,
        }

    def has_permission(self, required_role: "UserRole") -> bool:
        """Check if this role meets or exceeds the required role level."""
        hierarchy = self.hierarchy()
        return hierarchy[self.value] >= hierarchy[required_role.value]

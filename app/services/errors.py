from __future__ import annotations


class DomainError(Exception):
    """Base application/domain error."""


class UnauthorizedError(DomainError):
    """Raised when authentication credentials are missing or invalid."""


class NotFoundError(DomainError):
    """Raised when a requested resource does not exist or is hidden."""


class ForbiddenError(DomainError):
    """Raised when the caller lacks ownership or moderation permissions."""


class BadRequestError(DomainError):
    """Raised when a business rule or state precondition fails."""


class ConflictError(DomainError):
    """Raised when a unique constraint or conflicting state occurs."""

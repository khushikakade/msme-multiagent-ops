"""Custom domain and application exceptions."""


class AppError(Exception):
    """Base exception for all application-level errors."""


class DomainValidationError(AppError):
    """Raised when a business rule or domain invariant is violated."""


class ResourceNotFoundError(AppError):
    """Raised when a requested business-scoped resource does not exist."""


class ApprovalRequiredError(AppError):
    """Raised when an action requires explicit human approval before execution."""

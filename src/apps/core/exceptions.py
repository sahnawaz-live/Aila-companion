class AppError(Exception):
    status_code: int = 500
    error_code: str = "INTERNAL_ERROR"

    def __init__(self, message: str, details: dict | None = None):
        self.message = message
        self.details = details or {}
        super().__init__(message)


class NotFoundError(AppError):
    status_code = 404
    error_code = "NOT_FOUND"


class ValidationError(AppError):
    status_code = 422
    error_code = "VALIDATION_ERROR"


class AuthenticationError(AppError):
    status_code = 401
    error_code = "UNAUTHORIZED"


class AuthorizationError(AppError):
    status_code = 403
    error_code = "FORBIDDEN"


class ExternalServiceError(AppError):
    status_code = 502
    error_code = "EXTERNAL_SERVICE_ERROR"

    def __init__(
        self,
        message: str,
        service_name: str,
        original_error: Exception | None = None,
        details: dict | None = None,
    ):
        self.service_name = service_name
        self.original_error = original_error
        super().__init__(message, details)


class BusinessRuleError(AppError):
    status_code = 409
    error_code = "BUSINESS_RULE_VIOLATION"


class RateLimitError(AppError):
    status_code = 429
    error_code = "RATE_LIMITED"


class DeviceNotPairedError(AuthenticationError):
    error_code = "DEVICE_NOT_PAIRED"


class PassExpiredError(BusinessRuleError):
    error_code = "PASS_EXPIRED"


class PassRevokedError(BusinessRuleError):
    error_code = "PASS_REVOKED"


class AntiReplayError(AuthorizationError):
    error_code = "ANTI_REPLAY_VIOLATION"

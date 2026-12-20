class DomainError(Exception):
    code = "internal_error"
    http_status = 500
    message = "Internal error"


class SlotTakenError(DomainError):
    code = "slot_conflict"
    http_status = 409
    message = "Selected interval is already booked"


class LimitExceededError(DomainError):
    code = "booking_limit_reached"
    http_status = 409
    message = "No more than 5 active bookings allowed"


class IdempotencyConflictError(DomainError):
    code = "idempotency_conflict"
    http_status = 409
    message = "This Idempotency-Key was already used with a different body"


class NotOwnerError(DomainError):
    code = "forbidden"
    http_status = 403
    message = "You are not the owner of this booking"

class EmailAlreadyExistsError(Exception): pass
class SessionNotFoundError(Exception): pass
class InvalidOTPError(Exception): pass
class ExpiredOTPError(Exception): pass
class UserNotFoundError(Exception): pass
class EmailNotVerifiedError(Exception): pass
class EmailSendError(Exception): pass

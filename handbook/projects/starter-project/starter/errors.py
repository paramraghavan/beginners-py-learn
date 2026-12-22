"""The errors this project raises on purpose.

Raise one of these when you can explain the problem to the user.
cli.py prints the message and ends with the exit code.
Any other exception is a bug, so cli.py logs it in full.
"""


class AppError(Exception):
    exit_code = 1


class ConfigError(AppError):
    """A setting is missing or wrong."""
    exit_code = 2


class DataError(AppError):
    """The input can't be used."""
    exit_code = 4


class ServiceError(AppError):
    """Another system refused the request or didn't answer."""
    exit_code = 5


class TemporaryServiceError(ServiceError):
    """The same request may work in a moment, so it's worth trying again."""

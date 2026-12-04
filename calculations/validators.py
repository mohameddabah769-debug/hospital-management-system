"""Small input checks shared by both calculators."""
import math


class ValidationError(ValueError):
    """Raised when an input value is missing, not a number, or out of range."""


def positive_number(value, label):
    """Return value as float. It must be a finite number greater than zero."""
    if isinstance(value, bool) or value is None or value == "":
        raise ValidationError(f"{label} is required and must be a number.")
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{label} must be a number.")
    if not math.isfinite(number):
        raise ValidationError(f"{label} must be a finite number.")
    if number <= 0:
        raise ValidationError(f"{label} must be greater than 0.")
    return number


def non_negative_number(value, label):
    """Return value as float. It must be a finite number >= 0."""
    if isinstance(value, bool) or value is None or value == "":
        raise ValidationError(f"{label} is required and must be a number.")
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{label} must be a number.")
    if not math.isfinite(number) or number < 0:
        raise ValidationError(f"{label} must be 0 or more.")
    return number


def positive_integer(value, label, maximum=None):
    """Return value as int. Whole numbers only, at least 1."""
    if isinstance(value, bool) or value is None or value == "":
        raise ValidationError(f"{label} is required and must be a whole number.")
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{label} must be a whole number.")
    if not math.isfinite(number) or number != int(number):
        raise ValidationError(f"{label} must be a whole number.")
    number = int(number)
    if number < 1:
        raise ValidationError(f"{label} must be at least 1.")
    if maximum is not None and number > maximum:
        raise ValidationError(f"{label} must be at most {maximum}.")
    return number

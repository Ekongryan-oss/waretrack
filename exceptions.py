"""Custom exceptions for the WareTrack warehouse system."""


class WareTrackError(Exception):
    """Base class for all WareTrack errors."""


class LimitExceededError(WareTrackError):
    """Raised when a location has no room for more items."""


class DoubleCountingError(WareTrackError):
    """Raised when an item is recorded more than once."""


class UnknownRecordError(WareTrackError):
    """Raised when a supplier, location or item ID cannot be found."""


class TypeNotSupportedError(WareTrackError):
    """Raised when an item is not acceptable in a location."""

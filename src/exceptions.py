"""Custom exceptions so every error has a clear, meaningful name."""


class PlacementError(Exception):
    """Base class for all errors raised by this application."""


class DataFileError(PlacementError):
    """A file is missing, unreadable, empty or not in the expected format."""


class MissingColumnError(PlacementError):
    """The CSV file does not contain one or more required columns."""


class InvalidRecordError(PlacementError):
    """One row / record has bad data (wrong number, empty field, etc.)."""

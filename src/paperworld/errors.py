"""Errors that the shell shows to the user.

The shell shows the message of each error and continues.
"""


class PaperWorldError(Exception):
    """Report a problem that the user can fix."""


class UsageError(PaperWorldError):
    """Report a command that the user wrote incorrectly, or used at the wrong time."""


class FormatError(PaperWorldError):
    """Report a document that does not obey its strict format.

    All errors are held together, so that the user or the model can fix all
    of them in one step.

    Args:
        document: Name of the document, for example ``IDEA.md``.
        errors: One message for each error.
    """

    def __init__(self, document: str, errors: list[str]) -> None:
        self.document = document
        self.errors = errors
        lines = "\n".join(f"  - {error}" for error in errors)
        super().__init__(f"{document} does not obey its format:\n{lines}")

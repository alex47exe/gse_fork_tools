import os


def join_path(*parts):
    """Join path fragments with the host OS separator.

    Some path fragments still contain Windows-style backslashes. Normalizing
    them at join time keeps the same paths working on Windows, Linux and macOS.
    """
    normalized = (
        part.replace("\\", os.sep) if isinstance(part, str) else part
        for part in parts
    )
    return os.path.join(*normalized)

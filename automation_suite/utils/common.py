def get_project_root():
    """Returns the path to the project root directory."""
    from pathlib import Path
    return Path(__file__).resolve().parent.parent

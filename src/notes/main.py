"""
Main entry point for the Notes application.
"""

import tkinter as tk
from pathlib import Path

try:
    from dotenv import load_dotenv

    DOTENV_AVAILABLE = True
except ImportError:
    DOTENV_AVAILABLE = False

from notes.gui.app import NotesApp


def load_environment():
    """Load environment variables from .env file if it exists."""
    if not DOTENV_AVAILABLE:
        print("python-dotenv not installed, using system environment variables only")
        return

    # Look for .env file in project root
    env_path = Path(__file__).parent.parent.parent / ".env"
    if env_path.exists():
        load_dotenv(env_path)
        print(f"Loaded environment from: {env_path}")
    else:
        print("No .env file found, using defaults")


def main():
    """Launch the Notes application."""
    load_environment()
    root = tk.Tk()
    NotesApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

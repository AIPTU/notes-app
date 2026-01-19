"""
Main entry point for the Notes application.
"""

import tkinter as tk
from notes.gui.app import NotesApp


def main():
    """Launch the Notes application."""
    root = tk.Tk()
    NotesApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

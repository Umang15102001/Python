"""Application entry point launching the DriveSmart Pro Car Rental System GUI."""

from __future__ import annotations

import tkinter as tk

from src.app_context import build_app_context
from src.ui.app_ui import CarRentalApp


def main() -> None:
    """Initialize application context, launch Tkinter GUI, and close DB cleanly on exit."""
    context = build_app_context(seed=True)
    root = tk.Tk()
    CarRentalApp(root, context)
    try:
        root.mainloop()
    finally:
        context.db_manager.close()


if __name__ == "__main__":
    main()

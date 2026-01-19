"""
Statistics dialog window.
"""

import tkinter as tk


class StatisticsDialog:
    """Dialog showing note statistics."""

    def __init__(self, parent, note_manager, storage, colors, fonts):
        self.colors = colors
        self.fonts = fonts

        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Statistics")
        self.dialog.geometry("500x700")
        self.dialog.configure(bg=colors["bg_primary"])
        self.dialog.transient(parent)
        self.dialog.grab_set()

        self.create_widgets(note_manager, storage)

    def create_widgets(self, note_manager, _storage):
        """Create dialog widgets."""
        # Header
        header = tk.Frame(self.dialog, bg=self.colors["bg_primary"])
        header.pack(fill=tk.X, padx=32, pady=(32, 16))

        tk.Label(
            header,
            text="Statistics",
            bg=self.colors["bg_primary"],
            fg=self.colors["text_primary"],
            font=("SF Pro Display", 24, "bold"),
        ).pack(anchor=tk.W)

        # Scrollable content
        canvas_frame = tk.Frame(self.dialog, bg=self.colors["bg_primary"])
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=32)

        canvas = tk.Canvas(
            canvas_frame, bg=self.colors["bg_primary"], highlightthickness=0
        )
        scrollbar = tk.Scrollbar(
            canvas_frame,
            orient="vertical",
            command=canvas.yview,
            bg=self.colors["bg_primary"],
        )

        content = tk.Frame(canvas, bg=self.colors["bg_primary"])

        canvas.create_window((0, 0), window=content, anchor="nw", width=436)
        canvas.configure(yscrollcommand=scrollbar.set)

        def on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", on_mousewheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))

        content.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Statistics
        stats = note_manager.get_statistics()

        self.create_stat_card(content, "Total Notes", str(stats["total_notes"]), "📝")
        self.create_stat_card(content, "Total Tags", str(stats["total_tags"]), "🏷️")
        self.create_stat_card(content, "Total Words", f"{stats['total_words']:,}", "✍️")
        self.create_stat_card(
            content, "Avg Words/Note", str(stats["avg_words_per_note"]), "📊"
        )

        self.create_priority_section(content, stats["priority_breakdown"])
        self.create_close_button()

    def create_stat_card(self, parent, label, value, icon):
        """Create a statistics card."""
        card = tk.Frame(
            parent,
            bg=self.colors["bg_card"],
            highlightbackground=self.colors["border"],
            highlightthickness=1,
        )
        card.pack(fill=tk.X, pady=(0, 8))

        content = tk.Frame(card, bg=self.colors["bg_card"])
        content.pack(fill=tk.X, padx=20, pady=12)

        tk.Label(
            content, text=icon, bg=self.colors["bg_card"], font=("Arial", 20)
        ).pack(side=tk.LEFT, padx=(0, 12))

        text_frame = tk.Frame(content, bg=self.colors["bg_card"])
        text_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Label(
            text_frame,
            text=label,
            bg=self.colors["bg_card"],
            fg=self.colors["text_muted"],
            font=("SF Pro Text", 10),
        ).pack(anchor=tk.W, pady=(0, 2))

        tk.Label(
            text_frame,
            text=value,
            bg=self.colors["bg_card"],
            fg=self.colors["text_primary"],
            font=("SF Pro Display", 20, "bold"),
        ).pack(anchor=tk.W)

    def create_priority_section(self, parent, priority_breakdown):
        """Create priority distribution section."""
        priority_frame = tk.Frame(
            parent,
            bg=self.colors["bg_card"],
            highlightbackground=self.colors["border"],
            highlightthickness=1,
        )
        priority_frame.pack(fill=tk.X, pady=(8, 0))

        header_frame = tk.Frame(priority_frame, bg=self.colors["bg_card"])
        header_frame.pack(fill=tk.X, padx=20, pady=(16, 12))

        tk.Label(
            header_frame,
            text="Priority Distribution",
            bg=self.colors["bg_card"],
            fg=self.colors["text_primary"],
            font=("SF Pro Display", 14, "bold"),
        ).pack(anchor=tk.W)

        for priority, count in priority_breakdown.items():
            pf = tk.Frame(priority_frame, bg=self.colors["bg_card"])
            pf.pack(fill=tk.X, padx=20, pady=4)

            color = self.colors.get(priority, self.colors["none"])
            tk.Frame(pf, bg=color, width=4, height=16).pack(side=tk.LEFT, padx=(0, 12))

            tk.Label(
                pf,
                text=priority.capitalize(),
                bg=self.colors["bg_card"],
                fg=self.colors["text_secondary"],
                font=("SF Pro Text", 11),
            ).pack(side=tk.LEFT)

            tk.Label(
                pf,
                text=str(count),
                bg=self.colors["bg_card"],
                fg=self.colors["text_primary"],
                font=("SF Pro Display", 11, "bold"),
            ).pack(side=tk.RIGHT, padx=(0, 8))

        tk.Frame(priority_frame, bg=self.colors["bg_card"], height=16).pack(fill=tk.X)

    def create_close_button(self):
        """Create close button."""
        btn_frame = tk.Frame(self.dialog, bg=self.colors["bg_primary"])
        btn_frame.pack(fill=tk.X, padx=32, pady=(16, 32))

        close_btn = tk.Frame(
            btn_frame, bg=self.colors["accent"], cursor="hand2", height=44
        )
        close_btn.pack(fill=tk.X)
        close_btn.pack_propagate(False)

        tk.Label(
            close_btn,
            text="Close",
            bg=self.colors["accent"],
            fg=self.colors["text_primary"],
            font=("SF Pro Display", 11, "bold"),
        ).place(relx=0.5, rely=0.5, anchor=tk.CENTER)

        close_btn.bind("<Button-1>", lambda e: self.dialog.destroy())

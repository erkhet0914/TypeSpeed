
import tkinter as tk
from tkinter import ttk
import random
import time
import json
import os
from datetime import datetime

# ==============================
# TYPESPEED 2.0
# ==============================

APP_NAME = "TypeSpeed 2.0"
SAVE_FILE = "typing_records.json"

WORDS = {
    "English": """
    computer keyboard monitor technology programming developer
    practice improve accuracy speed challenge progress amazing
    future learning science creative powerful experience design
    gaming internet software application professional adventure
    success achievement focus discipline consistency knowledge
    explore discover create build develop imagine intelligent
    """
    .split(),

    "Mongolian": """
    монгол хэл бичиг ном сургууль мэдлэг боловсрол ирээдүй
    компьютер гар дэлгэц технологи программ хөгжүүлэлт
    суралцах дадлага амжилт хурд нарийвчлал туршлага
    бүтээлч хөгжил шинжлэх ухаан сонирхол чадвар
    зорилго хичээл зүтгэл тууштай байдал боломж
    """
    .split()
}

THEMES = {
    "Midnight": {
        "bg": "#111318",
        "panel": "#191c24",
        "text": "#d1d5db",
        "muted": "#777e8d",
        "accent": "#e5b94b",
        "correct": "#a3be8c",
        "wrong": "#bf616a",
        "cursor": "#e5b94b"
    },
    "Ocean": {
        "bg": "#101b2b",
        "panel": "#192a40",
        "text": "#d8e7f5",
        "muted": "#7890a8",
        "accent": "#61afef",
        "correct": "#98c379",
        "wrong": "#e06c75",
        "cursor": "#61afef"
    },
    "Forest": {
        "bg": "#142019",
        "panel": "#203127",
        "text": "#dce9df",
        "muted": "#82978a",
        "accent": "#98c379",
        "correct": "#b5d99c",
        "wrong": "#e06c75",
        "cursor": "#98c379"
    },
    "Purple": {
        "bg": "#191426",
        "panel": "#261e38",
        "text": "#e5ddf2",
        "muted": "#9485ad",
        "accent": "#c4a7e7",
        "correct": "#a3be8c",
        "wrong": "#e06c75",
        "cursor": "#c4a7e7"
    }
}


class TypeSpeed:

    def __init__(self, root):

        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("1050x750")
        self.root.minsize(850, 650)

        self.duration = 60
        self.time_left = 60
        self.language = "English"
        self.theme_name = "Midnight"

        self.start_time = None
        self.running = False
        self.finished = False
        self.timer_job = None

        self.words = []
        self.sentence = ""
        self.records = self.load_records()

        self.colors = THEMES[self.theme_name]

        self.create_interface()
        self.new_test()

    # ==============================
    # SAVE AND LOAD RECORDS
    # ==============================

    def load_records(self):

        try:
            if os.path.exists(SAVE_FILE):
                with open(SAVE_FILE, "r", encoding="utf-8") as file:
                    return json.load(file)
        except (OSError, json.JSONDecodeError):
            pass

        return []

    def save_records(self):

        try:
            with open(SAVE_FILE, "w", encoding="utf-8") as file:
                json.dump(
                    self.records,
                    file,
                    indent=4,
                    ensure_ascii=False
                )
        except OSError:
            self.status.config(text="Could not save records.")

    # ==============================
    # INTERFACE
    # ==============================

    def create_interface(self):

        self.root.configure(bg=self.colors["bg"])

        self.main = tk.Frame(
            self.root,
            bg=self.colors["bg"]
        )
        self.main.pack(fill="both", expand=True, padx=45, pady=25)

        # HEADER

        self.header = tk.Frame(
            self.main,
            bg=self.colors["bg"]
        )
        self.header.pack(fill="x")

        self.logo = tk.Label(
            self.header,
            text="TypeSpeed",
            font=("Arial", 29, "bold"),
            bg=self.colors["bg"],
            fg=self.colors["accent"]
        )
        self.logo.pack(side="left")

        self.version = tk.Label(
            self.header,
            text="2.0",
            font=("Arial", 12),
            bg=self.colors["bg"],
            fg=self.colors["muted"]
        )
        self.version.pack(side="left", padx=8, pady=12)

        self.theme_button = tk.Button(
            self.header,
            text="THEME",
            command=self.change_theme,
            relief="flat",
            font=("Arial", 10, "bold"),
            padx=12,
            pady=8
        )
        self.theme_button.pack(side="right")

        self.leader_button = tk.Button(
            self.header,
            text="LEADERBOARD",
            command=self.show_leaderboard,
            relief="flat",
            font=("Arial", 10, "bold"),
            padx=12,
            pady=8
        )
        self.leader_button.pack(side="right", padx=10)

        # SETTINGS

        self.settings = tk.Frame(
            self.main,
            bg=self.colors["panel"],
            padx=15,
            pady=15
        )
        self.settings.pack(fill="x", pady=30)

        self.language_var = tk.StringVar(value="English")
        self.duration_var = tk.StringVar(value="60")

        tk.Label(
            self.settings,
            text="LANGUAGE",
            font=("Arial", 10, "bold"),
            bg=self.colors["panel"],
            fg=self.colors["muted"]
        ).pack(side="left", padx=5)

        self.language_menu = ttk.Combobox(
            self.settings,
            textvariable=self.language_var,
            values=["English", "Mongolian"],
            state="readonly",
            width=12
        )
        self.language_menu.pack(side="left", padx=10)
        self.language_menu.bind(
            "<<ComboboxSelected>>",
            lambda event: self.new_test()
        )

        tk.Label(
            self.settings,
            text="TIME",
            font=("Arial", 10, "bold"),
            bg=self.colors["panel"],
            fg=self.colors["muted"]
        ).pack(side="left", padx=(25, 5))

        self.duration_menu = ttk.Combobox(
            self.settings,
            textvariable=self.duration_var,
            values=["15", "30", "60", "120"],
            state="readonly",
            width=7
        )
        self.duration_menu.pack(side="left", padx=10)
        self.duration_menu.bind(
            "<<ComboboxSelected>>",
            lambda event: self.new_test()
        )

        # STATS

        self.stats_frame = tk.Frame(
            self.main,
            bg=self.colors["bg"]
        )
        self.stats_frame.pack(fill="x", pady=15)

        self.wpm_label = self.create_stat(
            self.stats_frame, "WPM", "0"
        )

        self.accuracy_label = self.create_stat(
            self.stats_frame, "ACCURACY", "100%"
        )

        self.timer_label = self.create_stat(
            self.stats_frame, "TIME", "60"
        )

        self.best_label = self.create_stat(
            self.stats_frame, "PERSONAL BEST", "0"
        )

        # TYPING AREA

        self.typing_panel = tk.Frame(
            self.main,
            bg=self.colors["panel"],
            padx=25,
            pady=25
        )
        self.typing_panel.pack(fill="both", expand=True, pady=15)

        self.text_display = tk.Text(
            self.typing_panel,
            font=("Consolas", 19),
            wrap="word",
            height=6,
            bg=self.colors["panel"],
            fg=self.colors["text"],
            relief="flat",
            padx=5,
            pady=5,
            spacing1=8,
            spacing3=8,
            state="disabled",
            cursor="arrow"
        )
        self.text_display.pack(fill="both", expand=True)

        self.text_display.tag_config(
            "correct",
            foreground=self.colors["correct"]
        )

        self.text_display.tag_config(
            "wrong",
            foreground=self.colors["wrong"]
        )

        self.text_display.tag_config(
            "current",
            underline=True,
            foreground=self.colors["accent"]
        )

        # INPUT

        self.input_box = tk.Text(
            self.main,
            height=3,
            font=("Consolas", 15),
            bg=self.colors["panel"],
            fg=self.colors["text"],
            insertbackground=self.colors["accent"],
            relief="flat",
            padx=15,
            pady=12,
            wrap="word"
        )
        self.input_box.pack(fill="x", pady=10)

        self.input_box.bind(
            "<KeyRelease>",
            self.update_stats
        )

        self.input_box.bind(
            "<Return>",
            self.block_enter
        )

        # STATUS

        self.status = tk.Label(
            self.main,
            text="Start typing to begin!",
            font=("Arial", 12),
            bg=self.colors["bg"],
            fg=self.colors["muted"]
        )
        self.status.pack(pady=10)

        # BUTTONS

        self.buttons = tk.Frame(
            self.main,
            bg=self.colors["bg"]
        )
        self.buttons.pack(pady=10)

        self.restart_button = tk.Button(
            self.buttons,
            text="RESTART TEST",
            command=self.new_test,
            font=("Arial", 12, "bold"),
            padx=25,
            pady=12,
            relief="flat"
        )
        self.restart_button.pack(side="left", padx=10)

        self.results_button = tk.Button(
            self.buttons,
            text="MY RECORDS",
            command=self.show_leaderboard,
            font=("Arial", 12, "bold"),
            padx=25,
            pady=12,
            relief="flat"
        )
        self.results_button.pack(side="left", padx=10)

        self.apply_theme()

    def create_stat(self, parent, name, value):

        frame = tk.Frame(
            parent,
            bg=self.colors["bg"]
        )
        frame.pack(side="left", expand=True)

        tk.Label(
            frame,
            text=name,
            font=("Arial", 9, "bold"),
            bg=self.colors["bg"],
            fg=self.colors["muted"]
        ).pack()

        label = tk.Label(
            frame,
            text=value,
            font=("Arial", 23, "bold"),
            bg=self.colors["bg"],
            fg=self.colors["accent"]
        )
        label.pack(pady=5)

        return label

    # ==============================
    # THEME
    # ==============================

    def apply_theme(self):

        c = self.colors

        self.root.configure(bg=c["bg"])
        self.main.configure(bg=c["bg"])
        self.header.configure(bg=c["bg"])
        self.settings.configure(bg=c["panel"])
        self.stats_frame.configure(bg=c["bg"])
        self.typing_panel.configure(bg=c["panel"])
        self.buttons.configure(bg=c["bg"])

        self.logo.configure(bg=c["bg"], fg=c["accent"])
        self.version.configure(bg=c["bg"], fg=c["muted"])

        for label in [
            self.wpm_label,
            self.accuracy_label,
            self.timer_label,
            self.best_label
        ]:
            label.master.configure(bg=c["bg"])
            for widget in label.master.winfo_children():
                widget.configure(bg=c["bg"])

        self.text_display.configure(
            bg=c["panel"],
            fg=c["text"]
        )

        self.text_display.tag_config(
            "correct", foreground=c["correct"]
        )
        self.text_display.tag_config(
            "wrong", foreground=c["wrong"]
        )
        self.text_display.tag_config(
            "current", foreground=c["accent"]
        )

        self.input_box.configure(
            bg=c["panel"],
            fg=c["text"],
            insertbackground=c["accent"]
        )

        self.status.configure(
            bg=c["bg"],
            fg=c["muted"]
        )

        for button in [
            self.theme_button,
            self.leader_button,
            self.restart_button,
            self.results_button
        ]:
            button.configure(
                bg=c["accent"],
                fg="#111318",
                activebackground=c["text"],
                activeforeground=c["bg"]
            )

    def change_theme(self):

        names = list(THEMES.keys())
        index = names.index(self.theme_name)

        self.theme_name = names[
            (index + 1) % len(names)
        ]

        self.colors = THEMES[self.theme_name]
        self.apply_theme()
        self.update_display()

    # ==============================
    # GENERATE TEST
    # ==============================

    def new_test(self):

        self.stop_timer()

        self.language = self.language_var.get()
        self.duration = int(self.duration_var.get())
        self.time_left = self.duration

        self.start_time = None
        self.running = False
        self.finished = False

        word_list = WORDS[self.language]

        self.words = [
            random.choice(word_list)
            for _ in range(150)
        ]

        self.sentence = " ".join(self.words) + "."

        self.input_box.config(state="normal")
        self.input_box.delete("1.0", "end")

        self.update_display()

        self.wpm_label.config(text="0")
        self.accuracy_label.config(text="100%")
        self.timer_label.config(text=str(self.time_left))

        self.update_best()

        self.status.config(
            text="Start typing to begin!"
        )

        self.input_box.focus_set()

    def update_display(self):

        typed = self.input_box.get(
            "1.0", "end-1c"
        )

        self.text_display.config(state="normal")
        self.text_display.delete("1.0", "end")

        self.text_display.insert(
            "1.0", self.sentence
        )

        for i, char in enumerate(typed):

            if i >= len(self.sentence):
                break

            start = f"1.0+{i}c"
            end = f"1.0+{i + 1}c"

            tag = (
                "correct"
                if char == self.sentence[i]
                else "wrong"
            )

            self.text_display.tag_add(
                tag, start, end
            )

        if len(typed) < len(self.sentence):

            start = f"1.0+{len(typed)}c"
            end = f"1.0+{len(typed) + 1}c"

            self.text_display.tag_add(
                "current", start, end
            )

            self.text_display.see(start)

        self.text_display.config(state="disabled")

    # ==============================
    # TYPING CALCULATIONS
    # ==============================

    def get_stats(self):

        typed = self.input_box.get(
            "1.0", "end-1c"
        )

        correct = sum(
            1 for i, char in enumerate(typed)
            if i < len(self.sentence)
            and char == self.sentence[i]
        )

        elapsed = 0

        if self.start_time is not None:
            elapsed = max(
                (time.time() - self.start_time) / 60,
                0.001
            )

        wpm = int((correct / 5) / elapsed) if elapsed else 0

        accuracy = (
            int(correct / len(typed) * 100)
            if typed else 100
        )

        return wpm, accuracy, typed

    def update_stats(self, event=None):

        if self.finished:
            return

        if not self.running and self.start_time is None:

            if self.input_box.get("1.0", "end-1c"):

                self.start_time = time.time()
                self.running = True
                self.countdown()

        if not self.running:
            self.update_display()
            return

        wpm, accuracy, typed = self.get_stats()

        self.wpm_label.config(text=str(wpm))
        self.accuracy_label.config(text=f"{accuracy}%")

        self.update_display()

        if len(typed) >= len(self.sentence):

            self.finish_test()

    def block_enter(self, event):

        return "break"

    # ==============================
    # TIMER
    # ==============================

    def countdown(self):

        if not self.running:
            return

        self.timer_label.config(
            text=str(self.time_left)
        )

        if self.time_left <= 0:

            self.finish_test()
            return

        self.time_left -= 1

        self.timer_job = self.root.after(
            1000,
            self.countdown
        )

    def stop_timer(self):

        if self.timer_job is not None:

            self.root.after_cancel(
                self.timer_job
            )

            self.timer_job = None

    # ==============================
    # FINISH TEST
    # ==============================

    def finish_test(self):

        if self.finished:
            return

        self.finished = True
        self.running = False

        self.stop_timer()

        wpm, accuracy, typed = self.get_stats()

        self.input_box.config(state="disabled")

        self.wpm_label.config(text=str(wpm))
        self.accuracy_label.config(text=f"{accuracy}%")
        self.timer_label.config(text="0" if self.time_left <= 0 else str(self.time_left))

        record = {
            "wpm": wpm,
            "accuracy": accuracy,
            "language": self.language,
            "duration": self.duration,
            "date": datetime.now().strftime(
                "%Y-%m-%d %H:%M"
            )
        }

        self.records.append(record)

        self.records.sort(
            key=lambda x: x["wpm"],
            reverse=True
        )

        self.records = self.records[:100]

        self.save_records()
        self.update_best()

        self.status.config(
            text=f"TEST FINISHED!  {wpm} WPM  |  {accuracy}% ACCURACY"
        )

    # ==============================
    # PERSONAL BEST
    # ==============================

    def update_best(self):

        scores = [
            r["wpm"] for r in self.records
            if r["language"] == self.language
            and r["duration"] == self.duration
        ]

        best = max(scores) if scores else 0

        self.best_label.config(
            text=str(best)
        )

    # ==============================
    # LEADERBOARD
    # ==============================

    def show_leaderboard(self):

        window = tk.Toplevel(self.root)
        window.title("TypeSpeed Leaderboard")
        window.geometry("650x500")
        window.configure(bg=self.colors["bg"])

        tk.Label(
            window,
            text="YOUR LEADERBOARD",
            font=("Arial", 23, "bold"),
            bg=self.colors["bg"],
            fg=self.colors["accent"]
        ).pack(pady=20)

        frame = tk.Frame(
            window,
            bg=self.colors["panel"]
        )
        frame.pack(fill="both", expand=True, padx=25, pady=15)

        columns = (
            "Rank",
            "WPM",
            "Accuracy",
            "Language",
            "Time",
            "Date"
        )

        table = ttk.Treeview(
            frame,
            columns=columns,
            show="headings"
        )

        for col in columns:

            table.heading(col, text=col)
            table.column(col, width=90, anchor="center")

        table.column("Date", width=130)

        table.pack(fill="both", expand=True)

        for rank, record in enumerate(
            self.records[:20], start=1
        ):

            table.insert(
                "",
                "end",
                values=(
                    rank,
                    record["wpm"],
                    str(record["accuracy"]) + "%",
                    record["language"],
                    str(record["duration"]) + "s",
                    record["date"]
                )
            )

        if not self.records:

            tk.Label(
                frame,
                text="No records yet. Complete a test first!",
                bg=self.colors["panel"],
                fg=self.colors["text"]
            ).pack(pady=30)


# ==============================
# START APPLICATION
# ==============================

if __name__ == "__main__":

    root = tk.Tk()

    app = TypeSpeed(root)

    root.mainloop()

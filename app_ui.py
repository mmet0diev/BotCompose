import sys
import threading
import tkinter as tk
from pathlib import Path


def _fallback_resource_path(rel: str) -> str:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return str(base / rel)


class AppUI:
    def _set_window_icon(self, window: tk.Misc, is_root: bool = False) -> None:
        ico = Path(self.resource_path("robo.ico"))
        png = Path(self.resource_path("robo.png"))

        if ico.exists():
            try:
                if is_root and isinstance(window, tk.Tk):
                    window.iconbitmap(default=str(ico))
                window.iconbitmap(str(ico))
            except Exception:
                pass

        if png.exists():
            try:
                if self._icon_img is None:
                    self._icon_img = tk.PhotoImage(file=str(png))
                window.iconphoto(is_root, self._icon_img)
            except Exception:
                pass

    def __init__(
        self,
        bot=None,
        get_screen_resolution=None,
        height=None,
        manual_input=None,
        read_from_file=None,
        resource_path=None,
        width=None,
    ) -> None:
        if bot is None:
            raise ValueError("AppUI requires 'bot' to be passed from main.py.")

        self.bot = bot
        self.get_screen_resolution = get_screen_resolution or (lambda: "unknown")
        self.manual_input = manual_input
        self.read_from_file = read_from_file
        self.resource_path = resource_path or _fallback_resource_path
        self.width = width
        self.height = height
        self._icon_img = None

        self.root = tk.Tk()
        self._set_window_icon(self.root, is_root=True)
        self.root.title("Bot Controller")
        if self.width == 1366 and self.height == 768:
            self.root.geometry("600x400")
        elif self.width == 1920 and self.height == 1080:
            self.root.geometry("900x550")
        self.root.resizable(False, False)
        self.root.columnconfigure([0, 1, 2, 3], pad=20)
        self.root.rowconfigure([0, 1, 2, 3, 4, 5, 6, 7], pad=20)

        bot_label = tk.Label(self.root, text="BOTCOMPOSE", font=("Helvetica", 20), pady=5)
        screen_res_label = tk.Label(
            self.root,
            text=f"Screen Resolution: {self.get_screen_resolution()}",
            font=("Helvetica", 12),
        )

        mouse_filepath_entry = tk.Entry(self.root)
        kb_filepath_entry = tk.Entry(self.root)
        mouse_rec_btn = tk.Button(
            self.root,
            text="rec mouse",
            pady=5,
            command=lambda: self.callMouseRec(mouse_filepath_entry.get()),
        )
        kb_rec_btn = tk.Button(
            self.root,
            text="rec kb",
            pady=5,
            command=lambda: self.callKbRec(kb_filepath_entry.get()),
        )

        mouse_label1 = tk.Label(self.root, text="Enter output file path. -->")
        mouse_label2 = tk.Label(self.root, text="Enter number of re-plays -->")
        kb_label1 = tk.Label(self.root, text="Enter output file path. -->")
        kb_label2 = tk.Label(self.root, text="Enter number of re-plays -->")

        mouse_play_entry = tk.Entry(self.root, name="1")
        mouse_play_btn = tk.Button(
            self.root,
            text="play mouse",
            pady=5,
            command=lambda: self.replay_mouse_btn_clicked(mouse_play_entry),
        )
        kb_play_entry = tk.Entry(self.root)
        kb_play_btn = tk.Button(
            self.root,
            text="play kb",
            pady=5,
            command=lambda: self.replay_kb_btn_clicked(kb_play_entry),
        )

        file_read_label = tk.Label(self.root, text="Read from file ->")
        file_input_field = tk.Entry(self.root)
        file_read_btn = tk.Button(self.root, text="Run", pady=5)
        file_read_btn.configure(
            command=lambda: self.read_from_file(file_input_field.get())
        )

        manual_label = tk.Label(self.root, text="Run commands manually ->")
        man_input_field = tk.Entry(self.root)
        man_run_btn = tk.Button(
            self.root,
            text="Run",
            command=lambda: self.manual_input(man_input_field.get()),
        )

        bot_label.grid(row=0, column=0, columnspan=4)
        screen_res_label.grid(row=1, column=0, columnspan=4)

        mouse_label1.grid(row=2, column=0)
        mouse_filepath_entry.grid(row=2, column=1)
        mouse_rec_btn.grid(row=2, column=2)
        mouse_label2.grid(row=4, column=0)
        mouse_play_entry.grid(row=4, column=1)
        mouse_play_btn.grid(row=4, column=2)

        kb_label1.grid(row=3, column=0)
        kb_filepath_entry.grid(row=3, column=1)
        kb_rec_btn.grid(row=3, column=2)
        kb_label2.grid(row=5, column=0)
        kb_play_entry.grid(row=5, column=1)
        kb_play_btn.grid(row=5, column=2)

        file_read_label.grid(row=6, column=0)
        file_input_field.grid(row=6, column=1)
        file_read_btn.grid(row=6, column=2)
        manual_label.grid(row=7, column=0)
        man_input_field.grid(row=7, column=1)
        man_run_btn.grid(row=7, column=2)

        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(4, weight=1)
        bot_label.grid_configure(sticky="nsew")

        self.root.mainloop()

    def replay_mouse_btn_clicked(self, entry):
        value = entry.get()
        if value:
            try:
                reps = int(value)

                def execute_commands():
                    for _ in range(reps):
                        self.bot.play_mouse()

                execution_thread = threading.Thread(target=execute_commands)
                execution_thread.start()
            except ValueError:
                print("Invalid input. Please enter a valid integer.")
        else:
            def execute_commands():
                self.bot.play_mouse()

            execution_thread = threading.Thread(target=execute_commands)
            execution_thread.start()

    def replay_kb_btn_clicked(self, entry):
        value = entry.get()
        if value:
            try:
                reps = int(value)

                def execute_commands():
                    for _ in range(reps):
                        self.bot.play_kb()

                execution_thread = threading.Thread(target=execute_commands)
                execution_thread.start()
            except ValueError:
                print("Invalid input. Please enter a valid integer.")
        else:
            def execute_commands():
                self.bot.play_kb()

            execution_thread = threading.Thread(target=execute_commands)
            execution_thread.start()

    def callMouseRec(self, entry):
        def execute_commands():
            if entry == "":
                self.bot.rec_mouse()
            else:
                self.bot.rec_mouse(entry)

        execution_thread = threading.Thread(target=execute_commands)
        execution_thread.start()

    def callKbRec(self, entry):
        def execute_commands():
            if entry == "":
                self.bot.rec_kb()
            else:
                self.bot.rec_kb(entry)

        execution_thread = threading.Thread(target=execute_commands)
        execution_thread.start()

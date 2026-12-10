import tkinter as tk
from tkinter import messagebox

from core.i18n import APP_NAME, format_text, tr
from core.logic import (
    current_hhmm,
    find_asset_file,
    get_available_ringtones,
    load_config,
    parse_hhmm,
    play_alarm_sound,
    save_config,
)

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

FONT_MAIN = "DejaVu Sans"

THEME = {
    "bg": "#0f172a",
    "card": "#1e293b",
    "card_border": "#334155",
    "text": "#f8fafc",
    "muted": "#94a3b8",
    "accent": "#10b981",
    "primary": "#38bdf8",
    "warn": "#f59e0b",
    "danger": "#ef4444",
    "list_bg": "#0b1120",
}


class DesktopFocusApp:
    def __init__(self, root):
        self.root = root
        self.cfg = load_config()
        self.lang = self.cfg.get("language", "en")
        self.focus_minutes = int(self.cfg.get("focus_minutes", 25))
        self.time_left = self.focus_minutes * 60
        self.running = False
        self.tasks = self.cfg.get("tasks", [])
        self.bg_photo = None
        self.icon_photo = None

        ringtones = get_available_ringtones()
        if not self.cfg.get("selected_sound") and ringtones:
            self.cfg["selected_sound"] = ringtones[0]

        self.root.geometry("500x700")
        self.root.resizable(False, False)
        self.root.configure(bg=THEME["bg"])
        self.apply_icon()

        self.build_ui()
        self.refresh_timer_label()
        self.refresh_listbox()
        self.check_alarms()

    def apply_icon(self):
        icon_file = find_asset_file("icon")
        if icon_file:
            try:
                if HAS_PIL:
                    img = Image.open(icon_file).resize((256, 256), Image.Resampling.LANCZOS)
                    self.icon_photo = ImageTk.PhotoImage(img)
                else:
                    self.icon_photo = tk.PhotoImage(file=icon_file)
                self.root.iconphoto(True, self.icon_photo)
            except Exception:
                pass

    def load_bg(self):
        bg_file = find_asset_file("bg")
        if not bg_file:
            return None
        try:
            if HAS_PIL:
                img = Image.open(bg_file).resize((500, 700), Image.Resampling.LANCZOS)
                self.bg_photo = ImageTk.PhotoImage(img)
            else:
                self.bg_photo = tk.PhotoImage(file=bg_file)
            return self.bg_photo
        except Exception:
            return None

    def t(self, key: str) -> str:
        return tr(self.lang, key)

    def fmt(self, text: str) -> str:
        return format_text(text, self.lang, reshape_arabic=True)

    def build_ui(self):
        for w in self.root.winfo_children():
            w.destroy()

        self.root.title(self.t("app_title"))

        bg = self.load_bg()
        if bg:
            tk.Label(self.root, image=bg, bd=0).place(x=0, y=0, relwidth=1, relheight=1)

        header = tk.Frame(self.root, bg=THEME["card"], highlightbackground=THEME["card_border"], highlightthickness=1)
        header.pack(fill="x", padx=18, pady=(16, 10))

        title_box = tk.Frame(header, bg=THEME["card"])
        title_box.pack(side="left", padx=14, pady=10)

        tk.Label(title_box, text=APP_NAME, font=(FONT_MAIN, 16, "bold"), fg=THEME["primary"], bg=THEME["card"]).pack(anchor="w")
        tk.Label(title_box, text=self.fmt(self.t("subtitle")), font=(FONT_MAIN, 9), fg=THEME["muted"], bg=THEME["card"]).pack(anchor="w")

        tk.Button(
            header, text=self.fmt(self.t("settings_btn")),
            bg=THEME["card_border"], fg=THEME["text"], font=(FONT_MAIN, 9, "bold"),
            relief="flat", padx=10, pady=6, cursor="hand2", command=self.open_settings
        ).pack(side="right", padx=14)

        timer_card = tk.Frame(self.root, bg=THEME["card"], highlightbackground=THEME["card_border"], highlightthickness=1)
        timer_card.pack(fill="x", padx=18, pady=8)

        self.timer_label = tk.Label(timer_card, text="25:00", font=(FONT_MAIN, 44, "bold"), fg=THEME["accent"], bg=THEME["card"])
        self.timer_label.pack(pady=(16, 8))

        adjust_frame = tk.Frame(timer_card, bg=THEME["card"])
        adjust_frame.pack(pady=4)

        for label, delta in [("-5m", -5), ("+5m", 5)]:
            tk.Button(
                adjust_frame, text=label, width=5, bg=THEME["bg"], fg=THEME["text"],
                font=(FONT_MAIN, 9, "bold"), relief="flat", cursor="hand2",
                command=lambda d=delta: self.change_focus_minutes(d)
            ).pack(side="left", padx=4)

        self.minutes_entry = tk.Entry(
            adjust_frame, width=5, font=(FONT_MAIN, 10, "bold"),
            bg=THEME["list_bg"], fg=THEME["text"], insertbackground=THEME["text"],
            justify="center", relief="flat"
        )
        self.minutes_entry.insert(0, str(self.focus_minutes))
        self.minutes_entry.pack(side="left", padx=(10, 4), ipady=3)

        tk.Button(
            adjust_frame, text=self.fmt(self.t("set_min")), bg=THEME["primary"], fg="#0f172a",
            font=(FONT_MAIN, 9, "bold"), relief="flat", padx=8, cursor="hand2",
            command=self.set_custom_minutes
        ).pack(side="left", padx=4)

        btn_frame = tk.Frame(timer_card, bg=THEME["card"])
        btn_frame.pack(pady=(12, 16))

        tk.Button(
            btn_frame, text=self.fmt(self.t("start")), width=9, bg=THEME["accent"], fg="#0f172a",
            font=(FONT_MAIN, 10, "bold"), relief="flat", pady=5, cursor="hand2", command=self.start_timer
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            btn_frame, text=self.fmt(self.t("pause")), width=9, bg=THEME["warn"], fg="#0f172a",
            font=(FONT_MAIN, 10, "bold"), relief="flat", pady=5, cursor="hand2", command=self.pause_timer
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            btn_frame, text=self.fmt(self.t("reset")), width=10, bg=THEME["danger"], fg=THEME["text"],
            font=(FONT_MAIN, 10, "bold"), relief="flat", pady=5, cursor="hand2", command=self.reset_timer
        ).grid(row=0, column=2, padx=5)

        tasks_card = tk.Frame(self.root, bg=THEME["card"], highlightbackground=THEME["card_border"], highlightthickness=1)
        tasks_card.pack(fill="both", expand=True, padx=18, pady=(8, 16))

        tk.Label(tasks_card, text=self.fmt(self.t("new_task_label")), font=(FONT_MAIN, 10, "bold"), fg=THEME["text"], bg=THEME["card"]).pack(pady=(12, 6))

        input_frame = tk.Frame(tasks_card, bg=THEME["card"])
        input_frame.pack(pady=4)

        self.task_entry = tk.Entry(input_frame, width=25, font=(FONT_MAIN, 11), bg=THEME["list_bg"], fg=THEME["text"], insertbackground=THEME["text"], relief="flat")
        self.task_entry.grid(row=0, column=0, padx=5, ipady=4)

        self.time_entry = tk.Entry(input_frame, width=8, font=(FONT_MAIN, 11, "bold"), bg=THEME["list_bg"], fg=THEME["primary"], insertbackground=THEME["text"], justify="center", relief="flat")
        self.time_entry.insert(0, self.t("default_time"))
        self.time_entry.grid(row=0, column=1, padx=5, ipady=4)

        tk.Button(
            tasks_card, text=self.fmt(self.t("add_task")), bg=THEME["accent"], fg="#0f172a",
            font=(FONT_MAIN, 10, "bold"), relief="flat", padx=14, pady=5, cursor="hand2", command=self.add_task
        ).pack(pady=8)

        self.tasks_listbox = tk.Listbox(
            tasks_card, width=46, height=8, font=(FONT_MAIN, 10),
            bg=THEME["list_bg"], fg=THEME["text"], selectbackground=THEME["primary"],
            selectforeground="#0f172a", relief="flat", highlightthickness=1, highlightbackground=THEME["card_border"]
        )
        self.tasks_listbox.pack(pady=6, padx=14)

        tk.Button(
            tasks_card, text=self.fmt(self.t("delete_task")), bg=THEME["danger"], fg=THEME["text"],
            font=(FONT_MAIN, 9, "bold"), relief="flat", padx=12, pady=4, cursor="hand2", command=self.delete_task
        ).pack(pady=(4, 12))

    def persist(self):
        self.cfg["language"] = self.lang
        self.cfg["focus_minutes"] = self.focus_minutes
        self.cfg["tasks"] = self.tasks
        save_config(self.cfg)

    def refresh_timer_label(self):
        mins, secs = divmod(max(0, self.time_left), 60)
        self.timer_label.config(text=f"{mins:02d}:{secs:02d}")

    def change_focus_minutes(self, delta: int):
        self.focus_minutes = max(1, min(180, self.focus_minutes + delta))
        self.running = False
        self.time_left = self.focus_minutes * 60
        self.minutes_entry.delete(0, tk.END)
        self.minutes_entry.insert(0, str(self.focus_minutes))
        self.refresh_timer_label()
        self.persist()

    def set_custom_minutes(self):
        try:
            mins_val = int(self.minutes_entry.get().strip())
            if not (1 <= mins_val <= 180):
                raise ValueError()
        except ValueError:
            messagebox.showerror(self.fmt(self.t("warn_title")), self.fmt(self.t("err_mins_msg")))
            return
        self.focus_minutes = mins_val
        self.running = False
        self.time_left = self.focus_minutes * 60
        self.refresh_timer_label()
        self.persist()

    def refresh_listbox(self):
        self.tasks_listbox.delete(0, tk.END)
        for item in self.tasks:
            status = "✔" if item.get("triggered") else "⏰"
            self.tasks_listbox.insert(tk.END, self.fmt(f"[{item['time']}]  {item['title']}  {status}"))

    def add_task(self):
        title = self.task_entry.get().strip()
        if not title:
            messagebox.showwarning(self.fmt(self.t("warn_title")), self.fmt(self.t("warn_no_task")))
            return
        try:
            formatted_time = parse_hhmm(self.time_entry.get())
        except ValueError:
            messagebox.showerror(self.fmt(self.t("err_time_title")), self.fmt(self.t("err_time_msg")))
            return
        self.tasks.append({"title": title, "time": formatted_time, "triggered": False})
        self.tasks.sort(key=lambda x: x["time"])
        self.refresh_listbox()
        self.task_entry.delete(0, tk.END)
        self.persist()

    def delete_task(self):
        sel = self.tasks_listbox.curselection()
        if sel:
            self.tasks.pop(sel[0])
            self.refresh_listbox()
            self.persist()

    def check_alarms(self):
        now_str = current_hhmm()
        triggered_any = False
        for item in self.tasks:
            if not item.get("triggered") and item["time"] == now_str:
                item["triggered"] = True
                triggered_any = True
                self.refresh_listbox()
                play_alarm_sound(self.cfg.get("selected_sound", ""))
                messagebox.showinfo(
                    self.fmt(self.t("alarm_title")),
                    self.fmt(self.t("alarm_body").format(title=item["title"], time=item["time"]))
                )
        if triggered_any:
            self.persist()
        self.root.after(5000, self.check_alarms)

    def update_timer(self):
        if self.running and self.time_left > 0:
            self.time_left -= 1
            self.refresh_timer_label()
            self.root.after(1000, self.update_timer)
        elif self.running and self.time_left == 0:
            self.running = False
            play_alarm_sound(self.cfg.get("selected_sound", ""))
            messagebox.showinfo(self.fmt(self.t("done_title")), self.fmt(self.t("done_body")))

    def start_timer(self):
        if not self.running and self.time_left > 0:
            self.running = True
            self.update_timer()

    def pause_timer(self):
        self.running = False

    def reset_timer(self):
        self.running = False
        self.time_left = self.focus_minutes * 60
        self.refresh_timer_label()

    def open_settings(self):
        win = tk.Toplevel(self.root)
        win.title(self.fmt(self.t("settings_title")))
        win.geometry("430x350")
        win.configure(bg=THEME["card"])
        win.transient(self.root)
        win.grab_set()

        tk.Label(win, text=self.fmt(self.t("lang_label")), font=(FONT_MAIN, 10, "bold"), fg=THEME["text"], bg=THEME["card"]).pack(pady=(14, 6))

        lang_var = tk.StringVar(value=self.lang)
        lang_frame = tk.Frame(win, bg=THEME["card"])
        lang_frame.pack()

        for code, label in [("en", "English"), ("ar", "العربية"), ("fr", "Français")]:
            tk.Radiobutton(
                lang_frame, text=label, variable=lang_var, value=code,
                bg=THEME["card"], fg=THEME["text"], selectcolor=THEME["bg"],
                activebackground=THEME["card"], activeforeground=THEME["accent"], font=(FONT_MAIN, 10)
            ).pack(side="left", padx=8)

        tk.Label(win, text=self.fmt(self.t("sound_label")), font=(FONT_MAIN, 10, "bold"), fg=THEME["text"], bg=THEME["card"]).pack(pady=(16, 6))

        ringtones = get_available_ringtones()
        current_sound = self.cfg.get("selected_sound", "")
        if current_sound not in ringtones:
            current_sound = ringtones[0] if ringtones else ""
        sound_var = tk.StringVar(value=current_sound)

        if ringtones:
            tone_listbox = tk.Listbox(
                win, width=38, height=5, font=(FONT_MAIN, 10),
                bg=THEME["list_bg"], fg=THEME["text"], selectbackground=THEME["primary"],
                selectforeground="#0f172a", exportselection=False, relief="flat"
            )
            tone_listbox.pack(pady=4)
            for tone in ringtones:
                tone_listbox.insert(tk.END, tone)
            if current_sound in ringtones:
                idx = ringtones.index(current_sound)
                tone_listbox.selection_set(idx)
                tone_listbox.activate(idx)

            tone_listbox.bind("<<ListboxSelect>>", lambda e: sound_var.set(ringtones[tone_listbox.curselection()[0]]) if tone_listbox.curselection() else None)

            tk.Button(
                win, text=self.fmt(self.t("test_sound")), bg=THEME["warn"], fg="#0f172a",
                font=(FONT_MAIN, 9, "bold"), relief="flat", padx=10, pady=4,
                command=lambda: play_alarm_sound(sound_var.get())
            ).pack(pady=8)
        else:
            tk.Label(win, text=self.fmt(self.t("no_sounds_msg")), font=(FONT_MAIN, 9), fg=THEME["danger"], bg=THEME["card"]).pack(pady=10)

        def save_and_apply():
            self.lang = lang_var.get()
            self.cfg["language"] = self.lang
            self.cfg["selected_sound"] = sound_var.get()
            self.persist()
            self.build_ui()
            self.refresh_timer_label()
            self.refresh_listbox()
            messagebox.showinfo(self.fmt(self.t("settings_title")), self.fmt(self.t("saved_msg")))
            win.destroy()

        tk.Button(
            win, text=self.fmt(self.t("save")), bg=THEME["accent"], fg="#0f172a",
            font=(FONT_MAIN, 10, "bold"), relief="flat", padx=16, pady=6, command=save_and_apply
        ).pack(pady=10)


if __name__ == "__main__":
    root = tk.Tk()
    app = DesktopFocusApp(root)
    root.mainloop()

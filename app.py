import datetime
import json
import os
import shutil
import subprocess
import tkinter as tk
from tkinter import messagebox

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    HAS_ARABIC_LIBS = True
except ImportError:
    HAS_ARABIC_LIBS = False

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

APP_NAME = "ChronoFlow"
FONT_MAIN = "DejaVu Sans"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(BASE_DIR, "config.json")
SOUNDS_DIR = os.path.join(BASE_DIR, "sounds")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
ICON_PATH = os.path.join(ASSETS_DIR, "icon.png")
BG_PATH = os.path.join(ASSETS_DIR, "bg.png")

AUDIO_EXTS = (".wav", ".ogg", ".oga", ".mp3", ".m4a", ".flac")

# لوحة الألوان العصرية (Midnight Slate & Emerald)
THEME = {
    "bg": "#0f172a",          # خلفية رئيسية كحلية داكنة
    "card": "#1e293b",        # لون البطاقات والحاويات
    "card_border": "#334155", # حدود خفيفة
    "text": "#f8fafc",        # نص أبيض ناصع
    "muted": "#94a3b8",       # نص ثانوي هادئ
    "accent": "#10b981",      # أخضر زمردي للأزرار الرئيسية
    "primary": "#38bdf8",     # أزرق سماوي مشرق
    "warn": "#f59e0b",        # كهرماني للإيقاف المؤقت
    "danger": "#ef4444",      # أحمر حديث للحذف
    "list_bg": "#0b1120",     # خلفية قائمة المهام
}

TRANSLATIONS = {
    "en": {
        "app_title": APP_NAME,
        "subtitle": "Smart Focus Timer & Task Alarms",
        "settings_btn": "⚙ Settings",
        "start": "Start",
        "pause": "Pause",
        "reset": "Reset",
        "set_min": "Set",
        "new_task_label": "New Task & Alarm Time (HH:MM):",
        "default_time": "16:00",
        "add_task": "+ Add Scheduled Task",
        "delete_task": "Delete Selected",
        "warn_title": "Notice",
        "warn_no_task": "Please enter a task title first.",
        "err_time_title": "Invalid Time",
        "err_time_msg": "Enter time in HH:MM format (e.g. 16:30).",
        "err_mins_msg": "Enter minutes between 1 and 180.",
        "alarm_title": "Task Reminder",
        "alarm_body": "Task: {title}\nTime: {time}",
        "done_title": "Session Complete",
        "done_body": "Great job! Your focus session has finished.",
        "settings_title": f"{APP_NAME} — Settings",
        "lang_label": "Interface Language:",
        "sound_label": "Select Ringtone (from sounds folder):",
        "no_sounds_msg": "Put .mp3 / .wav / .ogg files inside the sounds folder.",
        "test_sound": "▶ Test Ringtone",
        "save": "Save Changes",
        "saved_msg": "Settings saved successfully.",
    },
    "ar": {
        "app_title": APP_NAME,
        "subtitle": "مؤقت التركيز الذكي ومنبه المهام",
        "settings_btn": "⚙ إعدادات",
        "start": "بدء",
        "pause": "إيقاف",
        "reset": "إعادة",
        "set_min": "تعيين",
        "new_task_label": "مهمة جديدة + وقت التنبيه (HH:MM):",
        "default_time": "16:00",
        "add_task": "+ إضافة مهمة بمنبه",
        "delete_task": "حذف المهمة المحددة",
        "warn_title": "تنبيه",
        "warn_no_task": "اكتب اسم المهمة أولاً.",
        "err_time_title": "صيغة الوقت",
        "err_time_msg": "اكتب الوقت بصيغة HH:MM مثل 16:30.",
        "err_mins_msg": "أدخل رقماً للدقائق بين 1 و 180.",
        "alarm_title": "حان وقت المهمة!",
        "alarm_body": "المهمة: {title}\nالوقت: {time}",
        "done_title": "انتهت الجلسة!",
        "done_body": "أحسنت! انتهت جلسة التركيز بنجاح.",
        "settings_title": f"{APP_NAME} — الإعدادات",
        "lang_label": "لغة الواجهة:",
        "sound_label": "اختر نغمة من مجلد sounds:",
        "no_sounds_msg": "ضع ملفات الصوت داخل مجلد sounds لتظهر هنا.",
        "test_sound": "▶ تجربة النغمة",
        "save": "حفظ الإعدادات",
        "saved_msg": "تم حفظ الإعدادات بنجاح.",
    },
    "fr": {
        "app_title": APP_NAME,
        "subtitle": "Minuteur Focus & Alarmes de Tâches",
        "settings_btn": "⚙ Paramètres",
        "start": "Démarrer",
        "pause": "Pause",
        "reset": "Réinitialiser",
        "set_min": "Définir",
        "new_task_label": "Nouvelle tâche + heure (HH:MM) :",
        "default_time": "16:00",
        "add_task": "+ Ajouter la tâche",
        "delete_task": "Supprimer sélection",
        "warn_title": "Attention",
        "warn_no_task": "Veuillez saisir le nom de la tâche.",
        "err_time_title": "Format d'heure",
        "err_time_msg": "Utilisez le format HH:MM (ex. 16:30).",
        "err_mins_msg": "Entrez un nombre de minutes entre 1 et 180.",
        "alarm_title": "Rappel de tâche !",
        "alarm_body": "Tâche : {title}\nHeure : {time}",
        "done_title": "Session terminée !",
        "done_body": "Bravo ! Session de concentration terminée.",
        "settings_title": f"{APP_NAME} — Paramètres",
        "lang_label": "Langue de l'interface :",
        "sound_label": "Choisir une sonnerie (dossier sounds) :",
        "no_sounds_msg": "Ajoutez des fichiers audio dans le dossier sounds.",
        "test_sound": "▶ Tester le son",
        "save": "Enregistrer",
        "saved_msg": "Paramètres enregistrés.",
    },
}


def get_available_ringtones():
    os.makedirs(SOUNDS_DIR, exist_ok=True)
    return sorted(
        f for f in os.listdir(SOUNDS_DIR)
        if os.path.isfile(os.path.join(SOUNDS_DIR, f)) and f.lower().endswith(AUDIO_EXTS)
    )


def load_config():
    default_cfg = {
        "language": "en",
        "selected_sound": "",
        "focus_minutes": 25,
        "tasks": [],
    }
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                default_cfg.update(json.load(f))
        except Exception:
            pass
    return default_cfg


def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def play_alarm_sound(selected_sound=""):
    candidates = []
    if selected_sound:
        chosen_path = os.path.join(SOUNDS_DIR, selected_sound)
        if os.path.exists(chosen_path):
            candidates.append(chosen_path)

    candidates.extend([
        "/usr/share/sounds/freedesktop/stereo/alarm-clock-elapsed.oga",
        "/usr/share/sounds/freedesktop/stereo/complete.oga",
        "/usr/share/sounds/ubuntu/stereo/message.ogg",
    ])
    found_sound = next((s for s in candidates if os.path.exists(s)), None)

    for player in ("paplay", "ffplay", "aplay"):
        if shutil.which(player) and found_sound:
            args = [player, "-nodisp", "-autoexit", found_sound] if player == "ffplay" else [player, found_sound]
            subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return

    print("\a", end="", flush=True)


class ChronoFlowApp:
    def __init__(self, root):
        self.root = root
        self.cfg = load_config()
        self.lang = self.cfg.get("language", "en")
        if self.lang not in TRANSLATIONS:
            self.lang = "en"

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
        self.apply_window_icon()

        self.build_ui()
        self.refresh_timer_label()
        self.refresh_listbox()
        self.check_alarms()

    def apply_window_icon(self):
        if os.path.exists(ICON_PATH):
            try:
                self.icon_photo = tk.PhotoImage(file=ICON_PATH)
                self.root.iconphoto(True, self.icon_photo)
            except Exception:
                pass

    def load_background_image(self):
        if not os.path.exists(BG_PATH):
            return None
        try:
            if HAS_PIL:
                img = Image.open(BG_PATH).resize((500, 700), Image.Resampling.LANCZOS)
                self.bg_photo = ImageTk.PhotoImage(img)
            else:
                self.bg_photo = tk.PhotoImage(file=BG_PATH)
            return self.bg_photo
        except Exception:
            return None

    def t(self, key: str) -> str:
        return TRANSLATIONS[self.lang].get(key, key)

    def fmt(self, text: str) -> str:
        if not text:
            return ""
        if self.lang == "ar" and HAS_ARABIC_LIBS:
            reshaped = arabic_reshaper.reshape(text)
            return get_display(reshaped)
        return text

    def build_ui(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        self.root.title(self.t("app_title"))

        # خلفية الصورة إذا كانت موجودة في assets/bg.png
        bg_img = self.load_background_image()
        if bg_img:
            bg_label = tk.Label(self.root, image=bg_img, bd=0)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        # الهيدر العلوي: شعار التطبيق + زر الإعدادات
        header = tk.Frame(self.root, bg=THEME["card"], highlightbackground=THEME["card_border"], highlightthickness=1)
        header.pack(fill="x", padx=18, pady=(16, 10))

        title_box = tk.Frame(header, bg=THEME["card"])
        title_box.pack(side="left", padx=14, pady=10)

        tk.Label(
            title_box, text=APP_NAME, font=(FONT_MAIN, 16, "bold"),
            fg=THEME["primary"], bg=THEME["card"]
        ).pack(anchor="w")

        tk.Label(
            title_box, text=self.fmt(self.t("subtitle")), font=(FONT_MAIN, 9),
            fg=THEME["muted"], bg=THEME["card"]
        ).pack(anchor="w")

        tk.Button(
            header, text=self.fmt(self.t("settings_btn")),
            bg=THEME["card_border"], fg=THEME["text"], activebackground=THEME["primary"],
            font=(FONT_MAIN, 9, "bold"), relief="flat", padx=10, pady=6, cursor="hand2",
            command=self.open_settings
        ).pack(side="right", padx=14)

        # بطاقة المؤقت
        timer_card = tk.Frame(self.root, bg=THEME["card"], highlightbackground=THEME["card_border"], highlightthickness=1)
        timer_card.pack(fill="x", padx=18, pady=8)

        self.timer_label = tk.Label(
            timer_card, text="25:00", font=(FONT_MAIN, 44, "bold"),
            fg=THEME["accent"], bg=THEME["card"]
        )
        self.timer_label.pack(pady=(16, 8))

        # أزرار تعديل مدة المؤقت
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

        # أزرار التشغيل والإيقاف
        btn_frame = tk.Frame(timer_card, bg=THEME["card"])
        btn_frame.pack(pady=(12, 16))

        tk.Button(
            btn_frame, text=self.fmt(self.t("start")), width=9, bg=THEME["accent"], fg="#0f172a",
            font=(FONT_MAIN, 10, "bold"), relief="flat", pady=5, cursor="hand2",
            command=self.start_timer
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            btn_frame, text=self.fmt(self.t("pause")), width=9, bg=THEME["warn"], fg="#0f172a",
            font=(FONT_MAIN, 10, "bold"), relief="flat", pady=5, cursor="hand2",
            command=self.pause_timer
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            btn_frame, text=self.fmt(self.t("reset")), width=10, bg=THEME["danger"], fg=THEME["text"],
            font=(FONT_MAIN, 10, "bold"), relief="flat", pady=5, cursor="hand2",
            command=self.reset_timer
        ).grid(row=0, column=2, padx=5)

        # بطاقة المهام والمنبهات
        tasks_card = tk.Frame(self.root, bg=THEME["card"], highlightbackground=THEME["card_border"], highlightthickness=1)
        tasks_card.pack(fill="both", expand=True, padx=18, pady=(8, 16))

        tk.Label(
            tasks_card, text=self.fmt(self.t("new_task_label")),
            font=(FONT_MAIN, 10, "bold"), fg=THEME["text"], bg=THEME["card"]
        ).pack(pady=(12, 6))

        input_frame = tk.Frame(tasks_card, bg=THEME["card"])
        input_frame.pack(pady=4)

        self.task_entry = tk.Entry(
            input_frame, width=25, font=(FONT_MAIN, 11),
            bg=THEME["list_bg"], fg=THEME["text"], insertbackground=THEME["text"], relief="flat"
        )
        self.task_entry.grid(row=0, column=0, padx=5, ipady=4)

        self.time_entry = tk.Entry(
            input_frame, width=8, font=(FONT_MAIN, 11, "bold"),
            bg=THEME["list_bg"], fg=THEME["primary"], insertbackground=THEME["text"],
            justify="center", relief="flat"
        )
        self.time_entry.insert(0, self.t("default_time"))
        self.time_entry.grid(row=0, column=1, padx=5, ipady=4)

        tk.Button(
            tasks_card, text=self.fmt(self.t("add_task")), bg=THEME["accent"], fg="#0f172a",
            font=(FONT_MAIN, 10, "bold"), relief="flat", padx=14, pady=5, cursor="hand2",
            command=self.add_task
        ).pack(pady=8)

        self.tasks_listbox = tk.Listbox(
            tasks_card, width=46, height=8, font=(FONT_MAIN, 10),
            bg=THEME["list_bg"], fg=THEME["text"], selectbackground=THEME["primary"],
            selectforeground="#0f172a", relief="flat", highlightthickness=1,
            highlightbackground=THEME["card_border"]
        )
        self.tasks_listbox.pack(pady=6, padx=14)

        tk.Button(
            tasks_card, text=self.fmt(self.t("delete_task")), bg=THEME["danger"], fg=THEME["text"],
            font=(FONT_MAIN, 9, "bold"), relief="flat", padx=12, pady=4, cursor="hand2",
            command=self.delete_task
        ).pack(pady=(4, 12))

    def persist_state(self):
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
        self.persist_state()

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
        self.persist_state()

    def refresh_listbox(self):
        self.tasks_listbox.delete(0, tk.END)
        for item in self.tasks:
            status = "✔" if item.get("triggered") else "⏰"
            line = f"[{item['time']}]  {item['title']}  {status}"
            self.tasks_listbox.insert(tk.END, self.fmt(line))

    def add_task(self):
        title = self.task_entry.get().strip()
        time_str = self.time_entry.get().strip()

        if not title:
            messagebox.showwarning(self.fmt(self.t("warn_title")), self.fmt(self.t("warn_no_task")))
            return

        try:
            formatted_time = datetime.datetime.strptime(time_str, "%H:%M").time().strftime("%H:%M")
        except ValueError:
            messagebox.showerror(self.fmt(self.t("err_time_title")), self.fmt(self.t("err_time_msg")))
            return

        self.tasks.append({"title": title, "time": formatted_time, "triggered": False})
        self.tasks.sort(key=lambda x: x["time"])
        self.refresh_listbox()
        self.task_entry.delete(0, tk.END)
        self.persist_state()

    def delete_task(self):
        selected = self.tasks_listbox.curselection()
        if selected:
            self.tasks.pop(selected[0])
            self.refresh_listbox()
            self.persist_state()

    def check_alarms(self):
        now_str = datetime.datetime.now().strftime("%H:%M")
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
            self.persist_state()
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

        tk.Label(
            win, text=self.fmt(self.t("lang_label")),
            font=(FONT_MAIN, 10, "bold"), fg=THEME["text"], bg=THEME["card"]
        ).pack(pady=(14, 6))

        lang_var = tk.StringVar(value=self.lang)
        lang_frame = tk.Frame(win, bg=THEME["card"])
        lang_frame.pack()

        for code, label in [("en", "English"), ("ar", "العربية"), ("fr", "Français")]:
            tk.Radiobutton(
                lang_frame, text=label, variable=lang_var, value=code,
                bg=THEME["card"], fg=THEME["text"], selectcolor=THEME["bg"],
                activebackground=THEME["card"], activeforeground=THEME["accent"],
                font=(FONT_MAIN, 10)
            ).pack(side="left", padx=8)

        tk.Label(
            win, text=self.fmt(self.t("sound_label")),
            font=(FONT_MAIN, 10, "bold"), fg=THEME["text"], bg=THEME["card"]
        ).pack(pady=(16, 6))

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

            def on_select_tone(event=None):
                sel = tone_listbox.curselection()
                if sel:
                    sound_var.set(ringtones[sel[0]])

            tone_listbox.bind("<<ListboxSelect>>", on_select_tone)

            tk.Button(
                win, text=self.fmt(self.t("test_sound")), bg=THEME["warn"], fg="#0f172a",
                font=(FONT_MAIN, 9, "bold"), relief="flat", padx=10, pady=4,
                command=lambda: play_alarm_sound(sound_var.get())
            ).pack(pady=8)
        else:
            tk.Label(
                win, text=self.fmt(self.t("no_sounds_msg")),
                font=(FONT_MAIN, 9), fg=THEME["danger"], bg=THEME["card"]
            ).pack(pady=10)

        def save_and_apply():
            self.lang = lang_var.get()
            self.cfg["language"] = self.lang
            self.cfg["selected_sound"] = sound_var.get()
            self.persist_state()
            self.build_ui()
            self.refresh_timer_label()
            self.refresh_listbox()
            messagebox.showinfo(self.fmt(self.t("settings_title")), self.fmt(self.t("saved_msg")))
            win.destroy()

        tk.Button(
            win, text=self.fmt(self.t("save")), bg=THEME["accent"], fg="#0f172a",
            font=(FONT_MAIN, 10, "bold"), relief="flat", padx=16, pady=6,
            command=save_and_apply
        ).pack(pady=10)


if __name__ == "__main__":
    root = tk.Tk()
    app = ChronoFlowApp(root)
    root.mainloop()
    
import os
from kivy.app import App
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

from core.i18n import APP_NAME, format_text, tr
from core.logic import (
    SOUNDS_DIR,
    current_hhmm,
    get_available_ringtones,
    load_config,
    parse_hhmm,
    save_config,
)


class AndroidFocusApp(App):
    def build(self):
        self.title = APP_NAME
        self.cfg = load_config()
        self.lang = self.cfg.get("language", "en")
        self.focus_minutes = int(self.cfg.get("focus_minutes", 25))
        self.time_left = self.focus_minutes * 60
        self.running = False
        self.tasks = self.cfg.get("tasks", [])
        self.selected_task_idx = None
        self.sound_obj = None

        ringtones = get_available_ringtones()
        if not self.cfg.get("selected_sound") and ringtones:
            self.cfg["selected_sound"] = ringtones[0]

        self.root_box = BoxLayout(orientation="vertical", padding=14, spacing=10)
        self.build_ui()

        Clock.schedule_interval(self.tick_timer, 1)
        Clock.schedule_interval(self.check_alarms, 5)
        return self.root_box

    def t(self, key):
        return tr(self.lang, key)

    def fmt(self, text):
        return format_text(text, self.lang, reshape_arabic=True)

    def play_sound(self, tone_name=""):
        tone = tone_name or self.cfg.get("selected_sound", "")
        if tone:
            path = os.path.join(SOUNDS_DIR, tone)
            if os.path.exists(path):
                if self.sound_obj:
                    self.sound_obj.stop()
                self.sound_obj = SoundLoader.load(path)
                if self.sound_obj:
                    self.sound_obj.play()

    def show_popup(self, title, body):
        content = BoxLayout(orientation="vertical", padding=12, spacing=10)
        content.add_widget(Label(text=self.fmt(body)))
        btn = Button(text="OK", size_hint_y=None, height=44)
        popup = Popup(title=self.fmt(title), content=content, size_hint=(0.85, 0.4))
        btn.bind(on_press=popup.dismiss)
        content.add_widget(btn)
        popup.open()

    def build_ui(self):
        self.root_box.clear_widgets()

        top = BoxLayout(size_hint_y=None, height=46, spacing=8)
        top.add_widget(Label(text=APP_NAME, bold=True, font_size="20sp"))
        settings_btn = Button(text=self.fmt(self.t("settings_btn")), size_hint_x=0.45)
        settings_btn.bind(on_press=lambda *_: self.open_settings())
        top.add_widget(settings_btn)
        self.root_box.add_widget(top)

        mins, secs = divmod(max(0, self.time_left), 60)
        self.timer_lbl = Label(
            text=f"{mins:02d}:{secs:02d}",
            font_size="44sp",
            bold=True,
            size_hint_y=None,
            height=80,
        )
        self.root_box.add_widget(self.timer_lbl)

        adj = BoxLayout(size_hint_y=None, height=42, spacing=6)
        b_minus = Button(text="-5m")
        b_minus.bind(on_press=lambda *_: self.change_minutes(-5))
        b_plus = Button(text="+5m")
        b_plus.bind(on_press=lambda *_: self.change_minutes(5))
        self.mins_input = TextInput(
            text=str(self.focus_minutes),
            multiline=False,
            input_filter="int",
            size_hint_x=0.4,
        )
        b_set = Button(text=self.fmt(self.t("set_min")))
        b_set.bind(on_press=lambda *_: self.set_minutes())
        for w in (b_minus, b_plus, self.mins_input, b_set):
            adj.add_widget(w)
        self.root_box.add_widget(adj)

        ctrl = BoxLayout(size_hint_y=None, height=46, spacing=6)
        b_start = Button(text=self.fmt(self.t("start")))
        b_start.bind(on_press=lambda *_: setattr(self, "running", True))
        b_pause = Button(text=self.fmt(self.t("pause")))
        b_pause.bind(on_press=lambda *_: setattr(self, "running", False))
        b_reset = Button(text=self.fmt(self.t("reset")))
        b_reset.bind(on_press=lambda *_: self.reset_timer())
        for w in (b_start, b_pause, b_reset):
            ctrl.add_widget(w)
        self.root_box.add_widget(ctrl)

        self.root_box.add_widget(
            Label(text=self.fmt(self.t("new_task_label")), size_hint_y=None, height=28)
        )

        inp = BoxLayout(size_hint_y=None, height=44, spacing=6)
        self.task_input = TextInput(
            hint_text=self.fmt(self.t("task_placeholder")), multiline=False
        )
        self.time_input = TextInput(
            text=self.t("default_time"), multiline=False, size_hint_x=0.35
        )
        inp.add_widget(self.task_input)
        inp.add_widget(self.time_input)
        self.root_box.add_widget(inp)

        b_add = Button(text=self.fmt(self.t("add_task")), size_hint_y=None, height=46)
        b_add.bind(on_press=lambda *_: self.add_task())
        self.root_box.add_widget(b_add)

        scroll = ScrollView()
        self.tasks_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=4)
        self.tasks_box.bind(minimum_height=self.tasks_box.setter("height"))
        scroll.add_widget(self.tasks_box)
        self.root_box.add_widget(scroll)

        b_del = Button(text=self.fmt(self.t("delete_task")), size_hint_y=None, height=44)
        b_del.bind(on_press=lambda *_: self.delete_selected())
        self.root_box.add_widget(b_del)

        self.refresh_tasks()

    def persist(self):
        self.cfg["language"] = self.lang
        self.cfg["focus_minutes"] = self.focus_minutes
        self.cfg["tasks"] = self.tasks
        save_config(self.cfg)

    def update_timer_text(self):
        mins, secs = divmod(max(0, self.time_left), 60)
        self.timer_lbl.text = f"{mins:02d}:{secs:02d}"

    def change_minutes(self, delta):
        self.focus_minutes = max(1, min(180, self.focus_minutes + delta))
        self.running = False
        self.time_left = self.focus_minutes * 60
        self.mins_input.text = str(self.focus_minutes)
        self.update_timer_text()
        self.persist()

    def set_minutes(self):
        try:
            val = int(self.mins_input.text.strip())
            if not (1 <= val <= 180):
                raise ValueError()
        except ValueError:
            self.show_popup(self.t("warn_title"), self.t("err_mins_msg"))
            return
        self.focus_minutes = val
        self.running = False
        self.time_left = self.focus_minutes * 60
        self.update_timer_text()
        self.persist()

    def reset_timer(self):
        self.running = False
        self.time_left = self.focus_minutes * 60
        self.update_timer_text()

    def tick_timer(self, dt):
        if self.running:
            if self.time_left > 0:
                self.time_left -= 1
                self.update_timer_text()
            else:
                self.running = False
                self.play_sound()
                self.show_popup(self.t("done_title"), self.t("done_body"))

    def refresh_tasks(self):
        self.tasks_box.clear_widgets()
        for idx, item in enumerate(self.tasks):
            status = "✔" if item.get("triggered") else "⏰"
            prefix = "▶ " if idx == self.selected_task_idx else ""
            btn = Button(
                text=self.fmt(f"{prefix}[{item['time']}] {item['title']} {status}"),
                size_hint_y=None,
                height=42,
            )
            btn.bind(on_press=lambda _, i=idx: self.select_task(i))
            self.tasks_box.add_widget(btn)

    def select_task(self, idx):
        self.selected_task_idx = idx
        self.refresh_tasks()

    def add_task(self):
        title = self.task_input.text.strip()
        if not title:
            self.show_popup(self.t("warn_title"), self.t("warn_no_task"))
            return
        try:
            fmt_time = parse_hhmm(self.time_input.text)
        except ValueError:
            self.show_popup(self.t("err_time_title"), self.t("err_time_msg"))
            return
        self.tasks.append({"title": title, "time": fmt_time, "triggered": False})
        self.tasks.sort(key=lambda x: x["time"])
        self.task_input.text = ""
        self.refresh_tasks()
        self.persist()

    def delete_selected(self):
        if self.selected_task_idx is not None and 0 <= self.selected_task_idx < len(self.tasks):
            self.tasks.pop(self.selected_task_idx)
            self.selected_task_idx = None
            self.refresh_tasks()
            self.persist()

    def check_alarms(self, dt):
        now_str = current_hhmm()
        changed = False
        for item in self.tasks:
            if not item.get("triggered") and item["time"] == now_str:
                item["triggered"] = True
                changed = True
                self.play_sound()
                self.show_popup(
                    self.t("alarm_title"),
                    self.t("alarm_body").format(title=item["title"], time=item["time"]),
                )
        if changed:
            self.refresh_tasks()
            self.persist()

    def open_settings(self):
        box = BoxLayout(orientation="vertical", padding=12, spacing=8)
        lang_row = BoxLayout(size_hint_y=None, height=40, spacing=6)
        for code, lbl in [("en", "English"), ("ar", "العربية"), ("fr", "Français")]:
            b = Button(text=lbl)
            b.bind(on_press=lambda _, c=code: self.set_lang(c))
            lang_row.add_widget(b)
        box.add_widget(lang_row)

        box.add_widget(Label(text=self.fmt(self.t("sound_label")), size_hint_y=None, height=28))
        tones = get_available_ringtones()
        for tone in tones:
            b = Button(text=tone, size_hint_y=None, height=38)
            b.bind(on_press=lambda _, t_name=tone: self.choose_tone(t_name))
            box.add_widget(b)

        close_b = Button(text=self.fmt(self.t("save")), size_hint_y=None, height=44)
        popup = Popup(
            title=self.fmt(self.t("settings_title")),
            content=box,
            size_hint=(0.9, 0.75),
        )
        close_b.bind(on_press=popup.dismiss)
        box.add_widget(close_b)
        popup.open()

    def set_lang(self, code):
        self.lang = code
        self.persist()
        self.build_ui()

    def choose_tone(self, tone_name):
        self.cfg["selected_sound"] = tone_name
        self.persist()
        self.play_sound(tone_name)


if __name__ == "__main__":
    AndroidFocusApp().run()

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    HAS_ARABIC_LIBS = True
except ImportError:
    HAS_ARABIC_LIBS = False

APP_NAME = "ChronoFlow"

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
        "task_placeholder": "Task title...",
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
        "task_placeholder": "اكتب اسم المهمة...",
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
        "task_placeholder": "Titre de la tâche...",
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


def tr(lang: str, key: str) -> str:
    return TRANSLATIONS.get(lang, TRANSLATIONS["en"]).get(key, key)


def format_text(text: str, lang: str, reshape_arabic: bool = True) -> str:
    if not text:
        return ""
    if reshape_arabic and lang == "ar" and HAS_ARABIC_LIBS:
        reshaped = arabic_reshaper.reshape(text)
        return get_display(reshaped)
    return text


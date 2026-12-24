import json
from pathlib import Path


def get_defaults(settings_page_structure):
    defaults_by_tab = {}

    for tab, fields in settings_page_structure.items():
        defaults_for_tab = {}

        for field in fields:
            field_key = field["key"]
            field_default = field["default"]
            defaults_for_tab[field_key] = field_default
        
        defaults_by_tab[tab] = defaults_for_tab
    
    return defaults_by_tab

def load_settings(SETTINGS_PATH: Path):
    with open("settings_page.json", "r", encoding="utf-8") as f:
        settings_structure = json.load(f)
    
    defaults = get_defaults(settings_structure)

    if SETTINGS_PATH.exists():
        with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
            settings = json.load(f)
    else:
        settings = {}
    
    for tab, fields in defaults.items():
        settings.setdefault(tab, {})

        for key, default in fields.items():
            settings[tab].setdefault(key, default)
    
    save_settings(settings, SETTINGS_PATH)

    return settings

def save_settings(settings, SETTINGS_PATH: Path):
    with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=1)
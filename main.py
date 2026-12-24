import hashlib
import json
import os
import sys
from pathlib import Path

import requests
from PySide6.QtCore import QStandardPaths, Qt
from PySide6.QtGui import QAction, QIcon, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFormLayout,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QSystemTrayIcon,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

import settings
import utils
from title_bar import TitleBar

PACKS_DIR = "packs"
CONFIG_DIRECTORY = None
SETTINGS_PATH = None

class App(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Wall")
        self.resize(800, 400)
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)

        self.settings = settings.load_settings(SETTINGS_PATH)

        self.sidebar = QWidget()
        self.sidebar.setStyleSheet("background-color: rgba(30, 30, 30, 40);")
        self.sidebar.setFixedWidth(100)

        sidebar_layout = QVBoxLayout(self.sidebar)

        self.store_btn = QPushButton("Store")
        self.library_btn = QPushButton("Library")
        self.favourites_btn = QPushButton("Favourites")

        sidebar_layout.addWidget(self.store_btn)
        sidebar_layout.addWidget(self.library_btn)
        sidebar_layout.addWidget(self.favourites_btn)

        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        sidebar_layout.addWidget(line)

        self.settings_btn = QPushButton("Settings")
        sidebar_layout.addWidget(self.settings_btn)

        sidebar_layout.addStretch()


        self.tabs = QStackedWidget()
        self.tabs.setStyleSheet("background-color: rgba(30, 30, 30, 80);")

        # STORE PAGE
        self.store_page = QScrollArea()
        self.store_page_content = QWidget()
        layout = QVBoxLayout(self.store_page_content)
        layout.addWidget(QLabel("Discover"))
        lineEdit = QLineEdit()
        lineEdit.setPlaceholderText("Search wallpapers and packs...")
        layout.addWidget(lineEdit)
        grid = QGridLayout()

        with open(LOCAL_STORE_CACHE_PATH, "r", encoding="utf-8") as f:
            local_store_cache = json.load(f)

        for index, pack in enumerate(local_store_cache["packs"]):
            row = index // 2
            column = index % 2

            listing_widget = QWidget()
            listing_widget_layout = QVBoxLayout(listing_widget)

            img_label = QLabel()
            img_pixmap = QPixmap(
                CONFIG_DIRECTORY / (hashlib.sha256(pack["cover_img"].encode("utf-8")).hexdigest() + Path(pack["cover_img"]).suffix)
            ).scaledToWidth(250)
            img_label.setPixmap(img_pixmap)
            listing_widget_layout.addWidget(img_label)

            name_label = QLabel(pack["name"])
            listing_widget_layout.addWidget(name_label)

            grid.addWidget(listing_widget, row, column)
        
        layout.addLayout(grid)
        layout.addStretch()

        self.store_page.setWidgetResizable(True)
        self.store_page.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.store_page.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.store_page.setWidget(self.store_page_content)

        # LIBRARY PAGE
        self.library_page = QScrollArea()
        self.library_page_content = QWidget()
        layout = QVBoxLayout(self.library_page_content)
        grid = QGridLayout()
        library_packs = []

        for pack in os.listdir(PACKS_DIR):
            if os.path.isdir(os.path.join(PACKS_DIR, pack)):
                if os.path.exists(os.path.join(PACKS_DIR, pack, "manifest.json")):
                    if utils.validate_pack_manifest(os.path.join(PACKS_DIR, pack, "manifest.json")):
                        with open(os.path.join(PACKS_DIR, pack, "manifest.json"), "r", encoding="utf-8") as f:
                            manifest = json.load(f)

                        manifest["path"] = os.path.join(PACKS_DIR, pack)
                        library_packs.append(manifest)
                    else:
                        print("error: invalid manifest")
                else:
                    print("error: manifest not found in pack")
            else:
                print("error: non-directory in packs directory.")

        for index, pack in enumerate(library_packs):
            row = index // 2
            column = index % 2

            listing_widget = QWidget()
            listing_widget_layout = QVBoxLayout(listing_widget)

            img_label = QLabel()
            img_pixmap = QPixmap(os.path.join(pack["path"], pack["cover_image"])).scaledToWidth(250)
            img_label.setPixmap(img_pixmap)
            img_label.setScaledContents(True)

            listing_widget_layout.addWidget(img_label)
            listing_widget_layout.addWidget(QLabel(pack["name"]))

            grid.addWidget(listing_widget, row, column)

        layout.addLayout(grid)
        layout.addStretch()

        self.library_page.setWidgetResizable(True)
        self.library_page.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
        self.library_page.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.library_page.setWidget(self.library_page_content)

        # FAVOURITES PAGE
        self.favourites_page = QWidget()
        layout = QVBoxLayout(self.favourites_page)
        layout.addWidget(QLabel("FAVOURITES HERE"))
        layout.addStretch()

        # SETTINGS PAGE
        self.settings_page = QTabWidget()

        with open("settings_page.json") as f:
            settings_page_structure = json.load(f)
        
        for tab, settings_values in settings_page_structure.items():
            section = QWidget()
            section_layout = QFormLayout(section)

            for setting in settings_values:
                widget = None

                if setting["type"] == "checkbox":
                    widget = QCheckBox(setting["label"])
                    widget.setStyleSheet("color: white;")
                    widget.setChecked(self.settings[tab][setting["key"]])

                    widget.toggled.connect(
                        lambda value, tab=tab, key=setting["key"]:
                            self.update_setting(tab, key, value)
                    )

                    section_layout.addRow(widget)
                
                elif setting["type"] == "combo":
                    widget = QComboBox()

                    for option in setting["options"]:
                        if type(option) == int:
                            option = str(option)

                        widget.addItem(
                            option.replace("_", "").capitalize(),
                            option
                        )

                    widget.setCurrentText(str(self.settings[tab][setting["key"]]))

                    section_layout.addRow(setting["label"], widget)
                
                elif setting["type"] == "line_edit":
                    widget = QLineEdit(self.settings[tab][setting["key"]])

                    section_layout.addRow(setting["label"], widget)
                
                if widget == None:
                    print(setting["type"] + " not supported")

            self.settings_page.addTab(section, tab)

        self.tabs.addWidget(self.store_page)
        self.tabs.addWidget(self.library_page)
        self.tabs.addWidget(self.favourites_page)
        self.tabs.addWidget(self.settings_page)

        self.store_btn.clicked.connect(lambda: self.tabs.setCurrentIndex(0))
        self.library_btn.clicked.connect(lambda: self.tabs.setCurrentIndex(1))
        self.favourites_btn.clicked.connect(lambda: self.tabs.setCurrentIndex(2))
        self.settings_btn.clicked.connect(lambda: self.tabs.setCurrentIndex(3))

        outer = QWidget()
        v = QVBoxLayout(outer)
        v.setContentsMargins(0,0,0,0)
        v.setSpacing(0)

        central = QWidget()
        central.setStyleSheet("background-color: rgba(30, 30, 30, 200);")
        h = QHBoxLayout(central)

        h.addWidget(self.sidebar)
        h.addWidget(self.tabs)

        self.title_bar = TitleBar(self)
        v.addWidget(self.title_bar)
        v.addWidget(central)

        self.setCentralWidget(outer)

        #
        # SYSTEM TRAY MENU
        #

        self.tray_menu = QMenu(self)

        wall_action = QAction("Wall", self)
        wall_action.setEnabled(False)
        self.tray_menu.addAction(wall_action)

        current_wallpaper_action = QAction("Current: Mountains", self)
        current_wallpaper_action.setEnabled(False)
        self.tray_menu.addAction(current_wallpaper_action)

        self.tray_menu.addSeparator()

        next_wallpaper_action = QAction("Next wallpaper", self)
        self.tray_menu.addAction(next_wallpaper_action)

        previous_wallpaper_action = QAction("Previous wallpaper", self)
        self.tray_menu.addAction(previous_wallpaper_action)

        pause_resume_rotation_action = QAction("Pause rotation", self)
        self.tray_menu.addAction(pause_resume_rotation_action)

        self.tray_menu.addSeparator()

        library_action = QAction("Library", self)
        library_action.triggered.connect(self.showNormal)
        self.tray_menu.addAction(library_action)

        store_action = QAction("Store", self)
        store_action.triggered.connect(self.showNormal)
        self.tray_menu.addAction(store_action)

        settings_action = QAction("Settings", self)
        settings_action.triggered.connect(self.showNormal)
        self.tray_menu.addAction(settings_action)

        self.tray_menu.addSeparator()

        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        self.tray_menu.addAction(quit_action)

        self.tray = QSystemTrayIcon(self)
        self.tray.setIcon(QIcon("icon.png"))
        self.tray.setContextMenu(self.tray_menu)
        self.tray.show()
    
    def closeEvent(self, event):
        self.hide()
        event.ignore()
    
    def update_setting(self, tab, key, value):
        self.settings[tab][key] = value
        settings.save_settings(self.settings, SETTINGS_PATH)
    
    def toggle_maximize(self):
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()

def download_file(url, filepath):
    r = requests.get(url, stream=True, timeout=15)
    try:
        r.raise_for_status()
    except requests.exceptions.HTTPError as err:
        msgbox = QMessageBox()
        msgbox.setText("Fatal error while downloading necessary application resources. Cannot reach github.com. Please check your internet connectivity.\n\n" + str(err))
        msgbox.exec()
        sys.exit("Fatal error while downloading necessary application resources, cannot reach github.com.")
    with open(filepath, "wb") as f:
        f.writelines(r.iter_content(chunk_size=8192))

app = QApplication(sys.argv)
app.setOrganizationName("The Wall Developers")
app.setApplicationName("Wall")
app.setQuitOnLastWindowClosed(False)

CONFIG_DIRECTORY = Path(
    QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.AppConfigLocation
    )
)

CONFIG_DIRECTORY.mkdir(parents=True, exist_ok=True)
SETTINGS_PATH = CONFIG_DIRECTORY / "settings.json.wall"
LOCAL_STORE_CACHE_PATH = CONFIG_DIRECTORY / "local_store_cache.json.wall"

if not os.path.exists(LOCAL_STORE_CACHE_PATH):
    download_file("https://raw.githubusercontent.com/VeryUsual/wall/refs/heads/main/store/store.json", LOCAL_STORE_CACHE_PATH)

with open(LOCAL_STORE_CACHE_PATH, "r", encoding="utf-8") as f:
    local_store_cache = json.load(f)

for pack in local_store_cache["packs"]:
    download_file(pack["cover_img"], CONFIG_DIRECTORY / (hashlib.sha256(pack["cover_img"].encode("utf-8")).hexdigest() + Path(pack["cover_img"]).suffix))

window = App()
window.show()
sys.exit(app.exec())
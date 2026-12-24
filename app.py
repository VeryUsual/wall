import json
import os
import sys

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction, QIcon, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QSystemTrayIcon,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

import utils

PACKS_DIR = "packs"

class App(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Wall")
        self.resize(800, 400)

        self.sidebar = QWidget()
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

        # STORE PAGE
        self.store_page = QWidget()
        layout = QVBoxLayout(self.store_page)
        layout.addWidget(QLabel("Discover"))
        lineEdit = QLineEdit()
        lineEdit.setPlaceholderText("Search wallpapers and packs...")
        layout.addWidget(lineEdit)
        layout.addStretch()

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

        general_settings_section = QWidget()
        general_settings_section_layout = QVBoxLayout(general_settings_section)
        general_settings_section_layout.addWidget(QLabel("General Settings"))
        self.settings_page.addTab(general_settings_section, "General")

        rotation_settings_section = QWidget()
        rotation_settings_section_layout = QVBoxLayout(rotation_settings_section)
        rotation_settings_section_layout.addWidget(QLabel("Rotation Settings"))
        self.settings_page.addTab(rotation_settings_section, "Rotation")

        # General - start on startup, start page (last, store, library), check for updates, language, confirm before exiting
        # Rotation - enable rotation, rotation interval, rotation mode either shuffle or
        #    sequentially (also have a setting of what to sequential by, date added, by alphabet, etc), prevent repeats on shuffle,
        #    wallpapers used (all, favourites, only certain collections), change on startup, rotate only certain times of the day or days of the week,
        #    automatically rotate after manual wallpaper change
        # Display - scaling (centre, tile, stretch, fill, fit, span), background colour
        # Notifications - todo
        # Storage - todo
        # Store - todo
        # Advanced - todo

        self.tabs.addWidget(self.store_page)
        self.tabs.addWidget(self.library_page)
        self.tabs.addWidget(self.favourites_page)
        self.tabs.addWidget(self.settings_page)

        self.store_btn.clicked.connect(lambda: self.tabs.setCurrentIndex(0))
        self.library_btn.clicked.connect(lambda: self.tabs.setCurrentIndex(1))
        self.favourites_btn.clicked.connect(lambda: self.tabs.setCurrentIndex(2))
        self.settings_btn.clicked.connect(lambda: self.tabs.setCurrentIndex(3))

        central = QWidget()
        h = QHBoxLayout(central)

        h.addWidget(self.sidebar)
        h.addWidget(self.tabs)

        self.setCentralWidget(central)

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


app = QApplication(sys.argv)
app.setQuitOnLastWindowClosed(False)
window = App()
window.show()
sys.exit(app.exec())
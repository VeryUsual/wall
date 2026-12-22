import sys

from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QPushButton,
    QSystemTrayIcon,
    QVBoxLayout,
    QWidget,
)


class App(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Wall")
        self.resize(600, 400)

        self.sidebar = QWidget()
        self.sidebar.setFixedWidth(170)
        layout = QVBoxLayout(self.sidebar)
        layout.addWidget(QPushButton("Store"))
        layout.addWidget(QPushButton("Library"))
        layout.addWidget(QPushButton("Favourites"))
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(line)
        layout.addWidget(QPushButton("Settings"))

        self.store_area = QWidget()
        layout = QVBoxLayout(self.store_area)
        layout.addWidget(QLabel("Discover"))
        lineEdit = QLineEdit()
        lineEdit.setPlaceholderText("Search wallpapers and packs...")
        layout.addWidget(lineEdit)
        layout.addStretch()

        central = QWidget()
        h = QHBoxLayout(central)
        h.addWidget(self.sidebar)
        h.addWidget(self.store_area)
        self.setCentralWidget(central)

        menu = QMenu(self)

        wall_action = QAction("Wall", self)
        wall_action.setEnabled(False)
        menu.addAction(wall_action)

        current_wallpaper_action = QAction("Current: Mountains", self)
        current_wallpaper_action.setEnabled(False)
        menu.addAction(current_wallpaper_action)

        menu.addSeparator()

        next_wallpaper_action = QAction("Next wallpaper", self)
        menu.addAction(next_wallpaper_action)

        previous_wallpaper_action = QAction("Previous wallpaper", self)
        menu.addAction(previous_wallpaper_action)

        pause_resume_rotation_action = QAction("Pause rotation", self)
        menu.addAction(pause_resume_rotation_action)

        menu.addSeparator()

        library_action = QAction("Library", self)
        library_action.triggered.connect(self.showNormal)
        menu.addAction(library_action)

        store_action = QAction("Store", self)
        store_action.triggered.connect(self.showNormal)
        menu.addAction(store_action)

        settings_action = QAction("Settings", self)
        settings_action.triggered.connect(self.showNormal)
        menu.addAction(settings_action)

        menu.addSeparator()

        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(QApplication.instance().quit)
        menu.addAction(quit_action)

        self.tray = QSystemTrayIcon(self)
        self.tray.setIcon(QIcon("icon.png"))
        self.tray.setContextMenu(menu)
        self.tray.show()
    
    def closeEvent(self, event):
        self.hide()
        event.ignore()

app = QApplication(sys.argv)
app.setQuitOnLastWindowClosed(False)
window = App()
window.show()
sys.exit(app.exec())
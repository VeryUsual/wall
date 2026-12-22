import sys

from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import QApplication, QLabel, QMainWindow, QMenu, QSystemTrayIcon


class App(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Wall")
        self.resize(400, 300)
        self.setCentralWidget(QLabel("WALL"))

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
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QWidget,
)


class TitleBar(QWidget):
    def __init__(self, window):
        super().__init__(window)
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setFixedHeight(32)
        self.setStyleSheet("background: rgba(30, 30, 30, 200);")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 0, 0, 0)

        title = QLabel("Wall")
        title.setStyleSheet("color: white; font-size: 22px; padding: 1px;")
        layout.addWidget(title)
        layout.addStretch()

        self.minimize_btn = QPushButton("─")
        self.maximize_btn = QPushButton("🗖")
        self.close_btn = QPushButton("✕")

        self.minimize_btn.clicked.connect(window.showMinimized)
        self.maximize_btn.clicked.connect(window.toggle_maximize)
        self.close_btn.clicked.connect(window.close)

        for button in (self.minimize_btn, self.maximize_btn, self.close_btn):
            button.setFixedSize(30, 26)
            button.setStyleSheet("QPushButton { border: none; background: rgba(30, 30, 30, 200); color: white; }\nQPushButton:hover {background: rgba(255, 255, 255, 30)}")
            layout.addWidget(button)
    
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._drag_pos = e.globalPosition().toPoint() - self.window().frameGeometry().topLeft()
            e.accept()
    
    def mouseMoveEvent(self, e):
        if self._drag_pos is not None and e.buttons() & Qt.LeftButton:
            self.window().move(e.globalPosition().toPoint() - self._drag_pos)
            e.accept()

    def mouseReleaseEvent(self, e):
        self._drag_pos = None

    def mouseDoubleClickEvent(self, e):
        self.window().toggle_maximize()
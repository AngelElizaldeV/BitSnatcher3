from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QStackedWidget, QFrame,
    QLineEdit, QScrollArea
)
from PyQt6.QtCore import Qt, QTimer

from app.settings import ffmpeg_exists, FFMPEG_PATH, FFPROBE_PATH
from app.components.video_card import VideoCard
from app.components.queue_panel import QueuePanel
from app.controllers.main_controller import MainController


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("BitSnatcher v3.0")
        self.resize(900, 560)
        self.setMinimumSize(820, 520)

        self.current_info = None
        self.last_analyzed_url = ""

        self.check_ffmpeg()

        main_widget = QWidget()
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.sidebar = QFrame()
        self.sidebar.setObjectName("sidebar")
        self.sidebar.setFixedWidth(205)

        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(14, 18, 14, 18)
        sidebar_layout.setSpacing(10)

        logo = QLabel("BitSnatcher")
        logo.setObjectName("logo")

        self.btn_home = QPushButton("Inicio")
        self.btn_queue = QPushButton("Cola")
        self.btn_settings = QPushButton("Ajustes")

        sidebar_layout.addWidget(logo)

        for btn in [
            self.btn_home,
            self.btn_queue,
            self.btn_settings,
        ]:
            btn.setObjectName("sideButton")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setCheckable(True)
            sidebar_layout.addWidget(btn)

        sidebar_layout.addStretch()

        self.pages = QStackedWidget()

        self.page_home = self.create_home_page()
        self.page_queue = self.create_queue_page()
        self.page_settings = self.create_simple_page("Ajustes")

        self.pages.addWidget(self.page_home)
        self.pages.addWidget(self.page_queue)
        self.pages.addWidget(self.page_settings)

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.pages)

        self.setCentralWidget(main_widget)

        self.controller = MainController(self)

        self.btn_home.clicked.connect(lambda: self.change_page(0, self.btn_home))
        self.btn_queue.clicked.connect(lambda: self.change_page(1, self.btn_queue))
        self.btn_settings.clicked.connect(lambda: self.change_page(2, self.btn_settings))

        self.video_card.add_queue_button.clicked.connect(self.add_to_queue)
        self.video_card.download_button.clicked.connect(self.download_now)

        self.analyze_timer = QTimer()
        self.analyze_timer.setSingleShot(True)
        self.analyze_timer.timeout.connect(self.controller.analyze)

        self.url_input.textChanged.connect(self.on_url_changed)

        self.change_page(0, self.btn_home)

    def check_ffmpeg(self):
        if ffmpeg_exists():
            print("FFmpeg encontrado:")
            print(FFMPEG_PATH)
            print(FFPROBE_PATH)
        else:
            print("FFmpeg NO encontrado. Revisa la carpeta bin.")

    def change_page(self, index, active_button):
        self.pages.setCurrentIndex(index)

        for btn in [
            self.btn_home,
            self.btn_queue,
            self.btn_settings,
        ]:
            btn.setChecked(False)

        active_button.setChecked(True)

    def create_home_page(self):
        page = QWidget()
        page_layout = QVBoxLayout(page)
        page_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setObjectName("mainScroll")

        content = QWidget()
        layout = QVBoxLayout(content)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        title = QLabel("Inicio")
        title.setObjectName("pageTitle")

        card = QFrame()
        card.setObjectName("mainCard")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(22, 20, 22, 22)
        card_layout.setSpacing(12)

        subtitle = QLabel("Nueva descarga")
        subtitle.setObjectName("cardTitle")

        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Pega aquí la URL del video o playlist")

        self.video_card = VideoCard()

        card_layout.addWidget(subtitle)
        card_layout.addWidget(self.url_input)
        card_layout.addWidget(self.video_card)

        layout.addWidget(title)
        layout.addWidget(card)
        layout.addStretch()

        scroll.setWidget(content)
        page_layout.addWidget(scroll)

        return page

    def create_queue_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(16)

        title = QLabel("Cola de descargas")
        title.setObjectName("pageTitle")

        self.start_queue_button = QPushButton("Descargar cola")
        self.start_queue_button.clicked.connect(self.start_queue)

        self.queue_panel = QueuePanel()

        layout.addWidget(title)
        layout.addWidget(self.start_queue_button)
        layout.addWidget(self.queue_panel)

        return page

    def create_simple_page(self, text):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(28, 24, 28, 24)

        title = QLabel(text)
        title.setObjectName("pageTitle")

        layout.addWidget(title)
        layout.addStretch()

        return page

    def on_url_changed(self, text):
        url = text.strip()

        if not url:
            self.current_info = None
            self.last_analyzed_url = ""
            self.video_card.set_waiting()
            return

        if url == self.last_analyzed_url:
            return

        self.analyze_timer.start(800)

    def is_valid_url(self, text):
        return text.startswith("http://") or text.startswith("https://")

    def add_to_queue(self):
        self.controller.add_to_queue()

    def download_now(self):
        self.controller.download_now()

    def start_queue(self):
        self.controller.start_queue()
from pathlib import Path

from PyQt6.QtCore import QObject
from PyQt6.QtWidgets import QFileDialog

from app.workers import AnalyzeWorker, ThumbnailWorker
from app.models.download_options import DownloadOptions
from app.settings import DOWNLOADS_DIR
from app.config.config_manager import ConfigManager
from app.models.download_session import DownloadSession
from app.managers.download_manager import DownloadManager


class MainController(QObject):
    def __init__(self, window):
        super().__init__()

        self.window = window
        self.current_analyze_worker = None
        self.thumbnail_worker = None

        self.config = ConfigManager()
        self.settings = self.config.load()

        self.window.video_card.folder_input.setText(self.settings.download_folder)
        self.window.video_card.folder_button.clicked.connect(self.select_download_folder)

        self.download_manager = DownloadManager()
        self.download_manager.session_added.connect(self.on_session_added)
        self.download_manager.session_updated.connect(self.on_session_updated)
        self.download_manager.queue_finished.connect(self.on_queue_finished)

    def analyze(self):
        url = self.window.url_input.text().strip()

        if not self.window.is_valid_url(url):
            return

        self.window.last_analyzed_url = url
        self.window.current_info = None
        self.window.video_card.set_analyzing()

        self.current_analyze_worker = AnalyzeWorker(url)
        self.current_analyze_worker.success.connect(self.on_analysis_success)
        self.current_analyze_worker.error.connect(self.on_analysis_error)
        self.current_analyze_worker.start()

    def on_analysis_success(self, info):
        self.window.current_info = info

        if info.item_type == "playlist":
            self.window.video_card.set_playlist_info(info)
        else:
            self.window.video_card.set_video_info(info)

        self.load_thumbnail(info.thumbnail)

    def on_analysis_error(self, message):
        self.window.current_info = None
        self.window.video_card.set_error(message)

    def load_thumbnail(self, thumbnail_url):
        self.thumbnail_worker = ThumbnailWorker(thumbnail_url)
        self.thumbnail_worker.success.connect(self.on_thumbnail_loaded)
        self.thumbnail_worker.error.connect(self.on_thumbnail_error)
        self.thumbnail_worker.start()

    def on_thumbnail_loaded(self, pixmap):
        self.window.video_card.set_thumbnail(pixmap)

    def on_thumbnail_error(self, message):
        print("No se pudo cargar miniatura:", message)

    def select_download_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self.window,
            "Seleccionar carpeta de descarga",
            self.window.video_card.folder_input.text() or self.settings.download_folder
        )

        if folder:
            self.window.video_card.folder_input.setText(folder)

            if self.settings.remember_last_folder:
                self.config.set_download_folder(folder)
                self.settings = self.config.load()

    def create_download_session(self):
        if not self.window.current_info:
            self.window.video_card.set_error("Primero pega un enlace válido.")
            return None

        selected_folder = self.window.video_card.folder_input.text().strip()

        if not selected_folder:
            selected_folder = self.settings.download_folder

        output_folder = Path(selected_folder) if selected_folder else DOWNLOADS_DIR

        options = DownloadOptions(
            url=self.window.url_input.text().strip(),
            output_format=self.window.video_card.format_combo.currentText(),
            quality=self.window.video_card.quality_combo.currentText(),
            output_folder=output_folder,
            selected_format=self.window.video_card.quality_combo.currentData(),
        )

        return DownloadSession(
            options=options,
            video_info=self.window.current_info,
        )


    def add_to_queue(self):
        session = self.create_download_session()

        if not session:
            return

        self.download_manager.add_session(session)
        self.window.url_input.clear()
        self.window.video_card.set_waiting()
        self.window.current_info = None
        self.window.last_analyzed_url = ""


    def download_now(self):
        session = self.create_download_session()

        if not session:
            return

        self.download_manager.download_now(session)


    def start_queue(self):
        self.download_manager.start_queue()

    def on_session_added(self, session):
        self.window.queue_panel.add_or_update_session(session)

    def on_session_updated(self, session):
        self.window.queue_panel.add_or_update_session(session)

        self.window.video_card.progress.setValue(session.progress)
        self.window.video_card.progress.setFormat(f"{session.progress}% - {session.speed}")

        self.window.video_card.download_button.setText("Agregar a cola")
        self.window.video_card.download_button.setEnabled(True)

    def on_queue_finished(self):
        self.window.video_card.download_button.setText("Agregar a cola")
        self.window.video_card.download_button.setEnabled(True)
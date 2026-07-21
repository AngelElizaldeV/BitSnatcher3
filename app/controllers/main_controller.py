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

        self.window.video_card.folder_input.setText(
            self.settings.download_folder
        )
        self.window.video_card.folder_button.clicked.connect(
            self.select_download_folder
        )

        self.download_manager = DownloadManager()

        self.download_manager.session_added.connect(
            self.on_session_added
        )
        self.download_manager.session_updated.connect(
            self.on_session_updated
        )
        self.download_manager.session_removed.connect(
            self.on_session_removed
        )
        self.download_manager.queue_finished.connect(
            self.on_queue_finished
        )

        self.window.queue_panel.open_folder_requested.connect(
            self.open_session_folder
        )
        self.window.queue_panel.change_folder_requested.connect(
            self.change_session_folder
        )
        self.window.queue_panel.remove_requested.connect(
            self.remove_session
        )
        self.window.queue_panel.cancel_requested.connect(
            self.cancel_session
        )
        self.window.queue_panel.retry_requested.connect(
            self.retry_session
        )
        self.window.queue_panel.clear_completed_requested.connect(
            self.clear_finished_sessions
        )

    def analyze(self):
        url = self.window.url_input.text().strip()

        if not self.window.is_valid_url(url):
            return

        self.window.last_analyzed_url = url
        self.window.current_info = None
        self.window.video_card.set_analyzing()

        self.current_analyze_worker = AnalyzeWorker(url)
        self.current_analyze_worker.success.connect(
            self.on_analysis_success
        )
        self.current_analyze_worker.error.connect(
            self.on_analysis_error
        )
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
        self.thumbnail_worker.success.connect(
            self.on_thumbnail_loaded
        )
        self.thumbnail_worker.error.connect(
            self.on_thumbnail_error
        )
        self.thumbnail_worker.start()

    def on_thumbnail_loaded(self, pixmap):
        self.window.video_card.set_thumbnail(pixmap)

    def on_thumbnail_error(self, message):
        print("No se pudo cargar miniatura:", message)

    def select_download_folder(self):
        folder = QFileDialog.getExistingDirectory(
            self.window,
            "Seleccionar carpeta de descarga",
            (
                self.window.video_card.folder_input.text()
                or self.settings.download_folder
            ),
        )

        if not folder:
            return

        self.window.video_card.folder_input.setText(folder)

        if self.settings.remember_last_folder:
            self.config.set_download_folder(folder)
            self.settings = self.config.load()

    def create_download_session(self):
        if not self.window.current_info:
            self.window.video_card.set_error(
                "Primero pega un enlace válido."
            )
            return None

        selected_folder = (
            self.window.video_card.folder_input.text().strip()
        )

        if not selected_folder:
            selected_folder = self.settings.download_folder

        output_folder = (
            Path(selected_folder)
            if selected_folder
            else DOWNLOADS_DIR
        )

        options = DownloadOptions(
            url=self.window.url_input.text().strip(),
            output_format=(
                self.window.video_card.format_combo.currentText()
            ),
            quality=(
                self.window.video_card.quality_combo.currentText()
            ),
            output_folder=output_folder,
            selected_format=(
                self.window.video_card.quality_combo.currentData()
            ),
        )

        return DownloadSession(
            options=options,
            video_info=self.window.current_info,
        )

    def add_to_queue(self):
        session = self.create_download_session()

        if session is None:
            return

        self.download_manager.add_session(session)
        self._reset_video_input()

    def download_now(self):
        session = self.create_download_session()

        if session is None:
            return

        self.download_manager.download_now(session)
        self._reset_video_input()

    def start_queue(self):
        self.download_manager.start_queue()

    def _reset_video_input(self):
        self.window.url_input.clear()
        self.window.video_card.set_waiting()
        self.window.current_info = None
        self.window.last_analyzed_url = ""

    def on_session_added(self, session):
        self.window.queue_panel.add_or_update_session(session)

    def on_session_updated(self, session):
        self.window.queue_panel.add_or_update_session(session)

        self.window.video_card.progress.setValue(session.progress)
        self.window.video_card.progress.setFormat(
            f"{session.progress}% - {session.speed}"
        )

        self.window.video_card.download_button.setText(
            "Agregar a cola"
        )
        self.window.video_card.download_button.setEnabled(True)

    def on_session_removed(self, session_id: str):
        self.window.queue_panel.remove_session(session_id)

    def on_queue_finished(self):
        self.window.video_card.download_button.setText(
            "Agregar a cola"
        )
        self.window.video_card.download_button.setEnabled(True)

    def open_session_folder(self, session_id: str):
        success, message = (
            self.download_manager.open_session_folder(session_id)
        )

        if not success:
            print("No se pudo abrir la carpeta:", message)

    def change_session_folder(self, session_id: str):
        session = self.download_manager.get_session(session_id)

        if session is None:
            return

        folder = QFileDialog.getExistingDirectory(
            self.window,
            "Cambiar carpeta de descarga",
            str(session.options.output_folder),
        )

        if not folder:
            return

        success, message = (
            self.download_manager.change_session_folder(
                session_id,
                folder,
            )
        )

        if not success:
            print("No se pudo cambiar la carpeta:", message)

    def remove_session(self, session_id: str):
        success, message = self.download_manager.remove_session(
            session_id
        )

        if not success:
            print("No se pudo eliminar la descarga:", message)

    def cancel_session(self, session_id: str):
        success, message = self.download_manager.cancel_session(
            session_id
        )

        if not success:
            print("No se pudo cancelar la descarga:", message)

    def retry_session(self, session_id: str):
        success, message = self.download_manager.retry_session(
            session_id
        )

        if not success:
            print("No se pudo reintentar la descarga:", message)

    def clear_finished_sessions(self):
        count, message = (
            self.download_manager.clear_finished_sessions()
        )

        if count == 0:
            print(message)
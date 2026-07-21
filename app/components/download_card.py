from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QFrame,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QSizePolicy,
)


STATUS_ICONS = {
    "pending": "⏳",
    "analyzing": "🔍",
    "downloading": "🟠",
    "completed": "🟢",
    "failed": "🔴",
    "paused": "⏸",
    "cancelled": "⚫",
}


class DownloadCard(QFrame):
    """
    Tarjeta visual para representar y controlar una DownloadSession.
    """

    cancel_requested = pyqtSignal(str)
    retry_requested = pyqtSignal(str)
    remove_requested = pyqtSignal(str)
    open_folder_requested = pyqtSignal(str)
    change_folder_requested = pyqtSignal(str)

    def __init__(self, session):
        super().__init__()
        self.session = session

        self.setObjectName("downloadCard")
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Maximum,
        )

        self._build_ui()
        self._connect_signals()
        self.update_session(session)

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(16, 14, 16, 14)
        main_layout.setSpacing(8)

        self.title_label = QLabel()
        self.title_label.setObjectName("downloadTitle")
        self.title_label.setWordWrap(True)

        self.status_label = QLabel()
        self.status_label.setObjectName("downloadStatus")

        self.folder_label = QLabel()
        self.folder_label.setObjectName("downloadFolder")
        self.folder_label.setWordWrap(True)

        self.speed_label = QLabel()
        self.speed_label.setObjectName("downloadSpeed")

        self.error_label = QLabel()
        self.error_label.setObjectName("downloadError")
        self.error_label.setWordWrap(True)
        self.error_label.hide()

        self.progress = QProgressBar()
        self.progress.setObjectName("downloadProgress")
        self.progress.setRange(0, 100)
        self.progress.setTextVisible(True)

        buttons_layout = QHBoxLayout()
        buttons_layout.setContentsMargins(0, 4, 0, 0)
        buttons_layout.setSpacing(8)

        self.open_folder_button = QPushButton("📂 Abrir carpeta")
        self.open_folder_button.setObjectName("downloadOpenButton")
        self.open_folder_button.setToolTip(
            "Abrir la carpeta de destino en el Explorador"
        )

        self.change_folder_button = QPushButton("✏ Cambiar ruta")
        self.change_folder_button.setObjectName(
            "downloadChangeFolderButton"
        )
        self.change_folder_button.setToolTip(
            "Cambiar la carpeta de destino de esta descarga"
        )

        self.retry_button = QPushButton("↻ Reintentar")
        self.retry_button.setObjectName("downloadRetryButton")
        self.retry_button.setToolTip(
            "Volver a colocar esta descarga en la cola"
        )

        self.cancel_button = QPushButton("✕ Cancelar")
        self.cancel_button.setObjectName("downloadCancelButton")
        self.cancel_button.setToolTip("Cancelar esta descarga")

        self.remove_button = QPushButton("🗑 Eliminar")
        self.remove_button.setObjectName("downloadRemoveButton")
        self.remove_button.setToolTip(
            "Quitar esta descarga de la lista sin borrar sus archivos"
        )

        buttons_layout.addWidget(self.open_folder_button)
        buttons_layout.addWidget(self.change_folder_button)
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.retry_button)
        buttons_layout.addWidget(self.cancel_button)
        buttons_layout.addWidget(self.remove_button)

        main_layout.addWidget(self.title_label)
        main_layout.addWidget(self.status_label)
        main_layout.addWidget(self.folder_label)
        main_layout.addWidget(self.speed_label)
        main_layout.addWidget(self.error_label)
        main_layout.addWidget(self.progress)
        main_layout.addLayout(buttons_layout)

    def _connect_signals(self):
        self.cancel_button.clicked.connect(
            lambda: self.cancel_requested.emit(self.session.id)
        )
        self.retry_button.clicked.connect(
            lambda: self.retry_requested.emit(self.session.id)
        )
        self.remove_button.clicked.connect(
            lambda: self.remove_requested.emit(self.session.id)
        )
        self.open_folder_button.clicked.connect(
            lambda: self.open_folder_requested.emit(self.session.id)
        )
        self.change_folder_button.clicked.connect(
            lambda: self.change_folder_requested.emit(self.session.id)
        )

    def update_session(self, session):
        self.session = session

        title = (
            session.video_info.title
            if session.video_info
            else "Descarga sin título"
        )
        status_key = session.status.name.lower()
        status_icon = STATUS_ICONS.get(status_key, "❔")

        self.title_label.setText(title)
        self.status_label.setText(
            f"{status_icon} {session.status.value}"
        )

        output_folder = str(session.options.output_folder)
        self.folder_label.setText(f"Destino: {output_folder}")
        self.folder_label.setToolTip(output_folder)

        self.speed_label.setText(
            f"Velocidad: {session.speed or '-'}"
        )
        self.progress.setValue(session.progress)

        self._update_error_message()
        self._update_progress_style(status_key)
        self._update_available_actions(status_key)

    def _update_error_message(self):
        error_message = getattr(self.session, "error_message", "")

        if error_message:
            self.error_label.setText(f"Error: {error_message}")
            self.error_label.setToolTip(error_message)
            self.error_label.show()
        else:
            self.error_label.clear()
            self.error_label.setToolTip("")
            self.error_label.hide()

    def _update_progress_style(self, status_key: str):
        self.progress.setProperty("status", status_key)

        style = self.progress.style()
        if style:
            style.unpolish(self.progress)
            style.polish(self.progress)

        self.progress.update()

    def _update_available_actions(self, status_key: str):
        self.open_folder_button.show()
        self.change_folder_button.hide()
        self.cancel_button.hide()
        self.retry_button.hide()
        self.remove_button.hide()

        if status_key == "pending":
            self.change_folder_button.show()
            self.cancel_button.show()
            self.remove_button.show()

        elif status_key in {"analyzing", "downloading"}:
            self.cancel_button.show()

        elif status_key == "completed":
            self.retry_button.show()
            self.remove_button.show()

        elif status_key in {"failed", "cancelled"}:
            self.change_folder_button.show()
            self.retry_button.show()
            self.remove_button.show()

        elif status_key == "paused":
            self.change_folder_button.show()
            self.retry_button.show()
            self.cancel_button.show()
            self.remove_button.show()
from pathlib import Path

from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QPushButton, QProgressBar, QLineEdit
)
from PyQt6.QtCore import Qt

from app.services.format_manager import build_video_options, format_video_label


class VideoCard(QFrame):
    def __init__(self):
        super().__init__()

        self.current_info = None
        self.thumbnail_url = ""

        self.setObjectName("videoCard")

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(18, 18, 18, 18)
        main_layout.setSpacing(12)

        # Header
        header_layout = QHBoxLayout()
        header_layout.setSpacing(14)

        self.thumbnail = QLabel("Sin miniatura")
        self.thumbnail.setObjectName("thumbnailBox")
        self.thumbnail.setFixedSize(150, 84)
        self.thumbnail.setAlignment(Qt.AlignmentFlag.AlignCenter)

        info_layout = QVBoxLayout()
        info_layout.setSpacing(3)

        self.title_label = QLabel("Esperando enlace...")
        self.title_label.setObjectName("videoTitle")
        self.title_label.setWordWrap(True)

        self.channel_label = QLabel("Canal: -")
        self.duration_label = QLabel("Duración: -")
        self.type_label = QLabel("Tipo: -")

        info_layout.addWidget(self.title_label)
        info_layout.addWidget(self.channel_label)
        info_layout.addWidget(self.duration_label)
        info_layout.addWidget(self.type_label)
        info_layout.addStretch()

        header_layout.addWidget(self.thumbnail)
        header_layout.addLayout(info_layout, 1)

        # Format row
        format_layout = QHBoxLayout()
        format_layout.setSpacing(10)

        self.format_combo = QComboBox()
        self.format_combo.addItems(["MP4", "MP3"])

        self.quality_combo = QComboBox()
        self.quality_combo.addItems(["2160p", "1440p", "1080p", "720p", "480p", "360p"])

        format_layout.addWidget(self.format_combo, 1)
        format_layout.addWidget(self.quality_combo, 2)

        # Folder row
        folder_layout = QHBoxLayout()
        folder_layout.setSpacing(10)

        self.folder_input = QLineEdit()
        self.folder_input.setReadOnly(True)
        self.folder_input.setPlaceholderText("Carpeta de descarga")

        self.folder_button = QPushButton("📂")
        self.folder_button.setObjectName("iconButton")
        self.folder_button.setFixedWidth(48)

        folder_layout.addWidget(self.folder_input, 1)
        folder_layout.addWidget(self.folder_button)

        # Action row
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(10)

        self.add_queue_button = QPushButton("+ Cola")
        self.download_button = QPushButton("Descargar")

        buttons_layout.addWidget(self.add_queue_button)
        buttons_layout.addWidget(self.download_button)

        self.progress = QProgressBar()
        self.progress.setValue(0)
        self.progress.setFormat("Esperando enlace...")

        main_layout.addLayout(header_layout)
        main_layout.addLayout(format_layout)
        main_layout.addLayout(folder_layout)
        main_layout.addLayout(buttons_layout)
        main_layout.addWidget(self.progress)

        self.format_combo.currentTextChanged.connect(self.update_quality_options)

    def set_folder_path(self, folder: str):
        self.folder_input.setText(folder)
        self.folder_input.setToolTip(folder)

    def update_quality_options(self, selected_format):
        self.quality_combo.clear()

        if selected_format == "MP3":
            self.quality_combo.addItems(["128 kbps", "192 kbps", "256 kbps", "320 kbps"])
            return

        if self.current_info:
            self.set_available_formats(self.current_info)
        else:
            self.quality_combo.addItems(["2160p", "1440p", "1080p", "720p", "480p", "360p"])

    def set_available_formats(self, info):
        self.quality_combo.clear()

        if info.item_type == "playlist":
            self.quality_combo.addItems(["1080p", "720p", "480p", "360p"])
            return

        formats = build_video_options(info)

        if not formats:
            self.quality_combo.addItems(["1080p", "720p", "480p", "360p"])
            return

        for fmt in formats:
            self.quality_combo.addItem(format_video_label(fmt), fmt)

    def set_waiting(self):
        self.current_info = None
        self.thumbnail.clear()
        self.thumbnail.setText("Sin miniatura")
        self.title_label.setText("Esperando enlace...")
        self.channel_label.setText("Canal: -")
        self.duration_label.setText("Duración: -")
        self.type_label.setText("Tipo: -")
        self.progress.setValue(0)
        self.progress.setFormat("Esperando enlace...")

    def set_analyzing(self):
        self.thumbnail.clear()
        self.thumbnail.setText("Cargando...")
        self.title_label.setText("Analizando enlace...")
        self.channel_label.setText("Canal: -")
        self.duration_label.setText("Duración: -")
        self.type_label.setText("Tipo: -")
        self.progress.setValue(0)
        self.progress.setFormat("Analizando...")

    def set_video_info(self, info):
        self.current_info = info
        self.thumbnail_url = info.thumbnail

        minutes = info.duration // 60 if info.duration else 0
        seconds = info.duration % 60 if info.duration else 0

        self.title_label.setText(info.title)
        self.channel_label.setText(f"Canal: {info.uploader}")
        self.duration_label.setText(f"Duración: {minutes}:{seconds:02d}")
        self.type_label.setText("Tipo: Video")
        self.progress.setFormat("Listo para descargar")

        self.set_available_formats(info)

    def set_playlist_info(self, info):
        self.current_info = info
        self.thumbnail_url = info.thumbnail
        self.thumbnail.setText("Playlist")

        self.title_label.setText(info.title)
        self.channel_label.setText(f"Canal: {info.uploader}")
        self.duration_label.setText("Duración: -")
        self.type_label.setText(f"Tipo: Playlist ({info.entries_count} videos)")
        self.progress.setFormat("Playlist detectada")

        self.set_available_formats(info)

    def set_error(self, message):
        self.title_label.setText("No se pudo analizar el enlace")
        self.channel_label.setText(message)
        self.duration_label.setText("Duración: -")
        self.type_label.setText("Tipo: -")
        self.progress.setFormat("Error")

    def set_thumbnail(self, pixmap):
        scaled = pixmap.scaled(
            self.thumbnail.size(),
            Qt.AspectRatioMode.KeepAspectRatioByExpanding,
            Qt.TransformationMode.SmoothTransformation
        )
        self.thumbnail.setPixmap(scaled)
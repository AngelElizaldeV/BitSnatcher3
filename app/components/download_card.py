from PyQt6.QtWidgets import QFrame, QVBoxLayout, QLabel, QProgressBar


STATUS_ICONS = {
    "pending": "⏳",
    "downloading": "🟠",
    "completed": "🟢",
    "failed": "🔴",
    "paused": "⏸",
    "cancelled": "⚫",
}


class DownloadCard(QFrame):
    def __init__(self, session):
        super().__init__()

        self.session = session
        self.setObjectName("downloadCard")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(7)

        self.title_label = QLabel()
        self.title_label.setObjectName("downloadTitle")
        self.title_label.setWordWrap(True)

        self.status_label = QLabel()
        self.folder_label = QLabel()
        self.speed_label = QLabel()

        self.progress = QProgressBar()

        layout.addWidget(self.title_label)
        layout.addWidget(self.status_label)
        layout.addWidget(self.folder_label)
        layout.addWidget(self.speed_label)
        layout.addWidget(self.progress)

        self.update_session(session)

    def update_session(self, session):
        self.session = session

        title = session.video_info.title if session.video_info else "Descarga sin título"
        status_key = session.status.name.lower()
        icon = STATUS_ICONS.get(status_key, "❔")

        self.title_label.setText(title)
        self.status_label.setText(f"{icon} {session.status.value}")
        self.folder_label.setText(f"Destino: {session.options.output_folder}")
        self.folder_label.setToolTip(str(session.options.output_folder))
        self.speed_label.setText(f"Velocidad: {session.speed or '-'}")

        self.progress.setProperty("status", status_key)
        self.progress.style().unpolish(self.progress)
        self.progress.style().polish(self.progress)
        self.progress.update()

        self.progress.setValue(session.progress)
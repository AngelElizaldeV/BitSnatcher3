from PyQt6.QtWidgets import QFrame, QVBoxLayout, QLabel, QProgressBar


class QueueCard(QFrame):
    def __init__(self):
        super().__init__()

        self.setObjectName("card")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        self.title_label = QLabel("Sin descargas en cola")
        self.title_label.setObjectName("cardTitle")

        self.status_label = QLabel("Estado: -")

        self.progress = QProgressBar()
        self.progress.setValue(0)

        layout.addWidget(self.title_label)
        layout.addWidget(self.status_label)
        layout.addWidget(self.progress)

    def set_session(self, session):
        title = session.video_info.title if session.video_info else "Descarga sin título"

        self.title_label.setText(title)
        self.status_label.setText(f"Estado: {session.status.value}")
        self.progress.setValue(session.progress)
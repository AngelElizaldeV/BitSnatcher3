from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QScrollArea

from app.components.download_card import DownloadCard


class QueuePanel(QWidget):
    def __init__(self):
        super().__init__()

        self.cards = {}

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(10)

        self.empty_label = QLabel("No hay descargas en cola")
        self.empty_label.setObjectName("emptyQueueLabel")

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setObjectName("queueScroll")

        self.content = QWidget()
        self.content.setObjectName("queueContent")

        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(0, 0, 8, 0)
        self.content_layout.setSpacing(10)

        self.content_layout.addWidget(self.empty_label)
        self.content_layout.addStretch()

        self.scroll.setWidget(self.content)

        main_layout.addWidget(self.scroll)

    def add_or_update_session(self, session):
        self.empty_label.hide()

        if session.id not in self.cards:
            card = DownloadCard(session)
            self.cards[session.id] = card
            self.content_layout.insertWidget(0, card)
        else:
            self.cards[session.id].update_session(session)
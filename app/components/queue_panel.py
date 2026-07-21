from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QPushButton,
)

from app.components.download_card import DownloadCard


class QueuePanel(QWidget):
    """
    Panel visual que contiene las tarjetas de descarga.
    """

    cancel_requested = pyqtSignal(str)
    change_folder_requested = pyqtSignal(str)
    retry_requested = pyqtSignal(str)
    remove_requested = pyqtSignal(str)
    open_folder_requested = pyqtSignal(str)
    clear_completed_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.cards: dict[str, DownloadCard] = {}
        self._build_ui()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(10)

        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 8, 0)
        header_layout.setSpacing(8)

        self.queue_title = QLabel("Cola de descargas")
        self.queue_title.setObjectName("queueTitle")

        self.clear_completed_button = QPushButton(
            "🧹 Limpiar finalizadas"
        )
        self.clear_completed_button.setObjectName(
            "clearCompletedButton"
        )
        self.clear_completed_button.setToolTip(
            "Quitar de la lista las descargas finalizadas, "
            "fallidas y canceladas"
        )
        self.clear_completed_button.clicked.connect(
            self.clear_completed_requested.emit
        )

        header_layout.addWidget(self.queue_title)
        header_layout.addStretch()
        header_layout.addWidget(self.clear_completed_button)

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

        main_layout.addLayout(header_layout)
        main_layout.addWidget(self.scroll)

        self._update_empty_state()

    def add_or_update_session(self, session):
        if session.id not in self.cards:
            card = DownloadCard(session)
            self._connect_card_signals(card)

            self.cards[session.id] = card
            self.content_layout.insertWidget(0, card)
        else:
            self.cards[session.id].update_session(session)

        self._update_empty_state()

    def remove_session(self, session_id: str):
        card = self.cards.pop(session_id, None)

        if card is None:
            return

        self.content_layout.removeWidget(card)
        card.deleteLater()
        self._update_empty_state()

    def clear_completed_sessions(self, session_ids: list[str]):
        for session_id in session_ids:
            self.remove_session(session_id)

        self._update_empty_state()

    def _connect_card_signals(self, card: DownloadCard):
        card.cancel_requested.connect(
            self.cancel_requested.emit
        )
        card.retry_requested.connect(
            self.retry_requested.emit
        )
        card.remove_requested.connect(
            self.remove_requested.emit
        )
        card.open_folder_requested.connect(
            self.open_folder_requested.emit
        )
        card.change_folder_requested.connect(
            self.change_folder_requested.emit
        )

    def _update_empty_state(self):
        has_cards = bool(self.cards)
        self.empty_label.setVisible(not has_cards)

        removable_statuses = {
            "completed",
            "failed",
            "cancelled",
        }

        has_finished_cards = any(
            card.session.status.name.lower() in removable_statuses
            for card in self.cards.values()
        )
        self.clear_completed_button.setEnabled(has_finished_cards)
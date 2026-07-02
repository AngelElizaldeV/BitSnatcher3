from PyQt6.QtCore import QObject, pyqtSignal

from app.models.download_session import DownloadSession, DownloadStatus
from app.workers import DownloadWorker


class DownloadManager(QObject):
    session_added = pyqtSignal(object)
    session_updated = pyqtSignal(object)
    queue_finished = pyqtSignal()

    def __init__(self):
        super().__init__()

        self.sessions: list[DownloadSession] = []
        self.current_session: DownloadSession | None = None
        self.current_worker: DownloadWorker | None = None

    def add_session(self, session: DownloadSession):
        self.sessions.append(session)
        self.session_added.emit(session)

    def download_now(self, session: DownloadSession):
        self.add_session(session)

        if not self.current_session:
            self.start_queue()

    def start_queue(self):
        if self.current_session:
            return

        self.start_next()

    def start_next(self):
        next_session = self.get_next_pending()

        if not next_session:
            self.current_session = None
            self.queue_finished.emit()
            return

        self.current_session = next_session
        self.current_session.start()
        self.session_updated.emit(self.current_session)

        self.current_worker = DownloadWorker(self.current_session.options)
        self.current_worker.progress.connect(self.on_progress)
        self.current_worker.success.connect(self.on_success)
        self.current_worker.error.connect(self.on_error)
        self.current_worker.start()

    def get_next_pending(self):
        for session in self.sessions:
            if session.status == DownloadStatus.PENDING:
                return session

        return None

    def on_progress(self, percent, speed):
        if not self.current_session:
            return

        self.current_session.update_progress(percent, speed)
        self.session_updated.emit(self.current_session)

    def on_success(self, message):
        if not self.current_session:
            return

        self.current_session.complete()
        self.session_updated.emit(self.current_session)

        self.current_session = None
        self.current_worker = None

        self.start_next()

    def on_error(self, message):
        if not self.current_session:
            return

        self.current_session.fail(message)
        self.session_updated.emit(self.current_session)

        self.current_session = None
        self.current_worker = None

        self.start_next()
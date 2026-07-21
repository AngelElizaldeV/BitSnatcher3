from pathlib import Path

from PyQt6.QtCore import QObject, pyqtSignal

from app.services.folder_service import FolderService
from app.models.download_session import (
    DownloadSession,
    DownloadStatus,
)
from app.workers import DownloadWorker


class DownloadManager(QObject):
    """
    Administra las sesiones, la cola y los workers de descarga.
    """

    session_added = pyqtSignal(object)
    session_updated = pyqtSignal(object)
    session_removed = pyqtSignal(str)
    queue_finished = pyqtSignal()

    def __init__(self):
        super().__init__()

        self.sessions: dict[str, DownloadSession] = {}
        self.queue: list[str] = []
        self.active_workers: dict[str, DownloadWorker] = {}

        self.max_concurrent_downloads = 1
        self._queue_was_active = False

    def add_session(self, session: DownloadSession):
        if session.id in self.sessions:
            return

        self.sessions[session.id] = session
        self.queue.append(session.id)
        self.session_added.emit(session)

    def download_now(self, session: DownloadSession):
        self.add_session(session)
        self.start_queue()

    def start_queue(self):
        if self._has_pending_sessions():
            self._queue_was_active = True

        self._fill_available_worker_slots()

    def get_session(
        self,
        session_id: str,
    ) -> DownloadSession | None:
        return self.sessions.get(session_id)

    def get_all_sessions(self) -> list[DownloadSession]:
        return list(self.sessions.values())

    def get_pending_sessions(self) -> list[DownloadSession]:
        pending_sessions = []

        for session_id in self.queue:
            session = self._get_session(session_id)

            if (
                session is not None
                and session.status == DownloadStatus.PENDING
            ):
                pending_sessions.append(session)

        return pending_sessions

    def is_session_active(self, session_id: str) -> bool:
        return session_id in self.active_workers

    def open_session_folder(
        self,
        session_id: str,
    ) -> tuple[bool, str]:
        session = self._get_session(session_id)

        if session is None:
            return False, "No se encontró la descarga solicitada."

        return FolderService.open_folder(
            session.options.output_folder
        )

    def change_session_folder(
        self,
        session_id: str,
        folder_path,
    ) -> tuple[bool, str]:
        session = self._get_session(session_id)

        if session is None:
            return False, "No se encontró la descarga solicitada."

        if self.is_session_active(session_id):
            return (
                False,
                "No se puede cambiar la ruta durante una descarga.",
            )

        if session.status == DownloadStatus.COMPLETED:
            return (
                False,
                "No se puede cambiar la ruta de una descarga finalizada.",
            )

        session.options.output_folder = Path(folder_path)
        self._emit_session_updated(session)

        return True, "Ruta actualizada."

    def remove_session(
        self,
        session_id: str,
    ) -> tuple[bool, str]:
        session = self._get_session(session_id)

        if session is None:
            return False, "No se encontró la descarga solicitada."

        if self.is_session_active(session_id):
            return (
                False,
                "No se puede eliminar una descarga activa. "
                "Cancélala primero.",
            )

        self._remove_from_queue(session_id)
        self.sessions.pop(session_id, None)
        self.session_removed.emit(session_id)

        self._check_queue_finished()
        return True, "Descarga eliminada de la lista."

    def cancel_session(
        self,
        session_id: str,
    ) -> tuple[bool, str]:
        session = self._get_session(session_id)

        if session is None:
            return False, "No se encontró la descarga solicitada."

        if session.status == DownloadStatus.CANCELLED:
            return False, "La descarga ya está cancelada."

        if session.status in {
            DownloadStatus.COMPLETED,
            DownloadStatus.FAILED,
        }:
            return (
                False,
                "Esta descarga ya terminó y no puede cancelarse.",
            )

        worker = self.active_workers.get(session_id)

        if worker is not None:
            worker.request_cancel()
        else:
            self._remove_from_queue(session_id)

        session.cancel()
        self._emit_session_updated(session)

        if worker is None:
            self._check_queue_finished()

        return True, "Cancelación solicitada."

    def retry_session(
        self,
        session_id: str,
    ) -> tuple[bool, str]:
        session = self._get_session(session_id)

        if session is None:
            return False, "No se encontró la descarga solicitada."

        if self.is_session_active(session_id):
            return (
                False,
                "No se puede reintentar una descarga activa.",
            )

        retryable_statuses = {
            DownloadStatus.COMPLETED,
            DownloadStatus.FAILED,
            DownloadStatus.CANCELLED,
            DownloadStatus.PAUSED,
        }

        if session.status not in retryable_statuses:
            return (
                False,
                "La descarga todavía no está lista para reintentarse.",
            )

        session.retry()

        if session_id not in self.queue:
            self.queue.append(session_id)

        self._emit_session_updated(session)
        self.start_queue()

        return True, "Descarga colocada nuevamente en la cola."

    def clear_finished_sessions(self) -> tuple[int, str]:
        removable_statuses = {
            DownloadStatus.COMPLETED,
            DownloadStatus.FAILED,
            DownloadStatus.CANCELLED,
        }

        removable_ids = [
            session_id
            for session_id, session in self.sessions.items()
            if (
                session.status in removable_statuses
                and not self.is_session_active(session_id)
            )
        ]

        for session_id in removable_ids:
            self._remove_from_queue(session_id)
            self.sessions.pop(session_id, None)
            self.session_removed.emit(session_id)

        self._check_queue_finished()

        count = len(removable_ids)

        if count == 0:
            return 0, "No hay descargas finalizadas para limpiar."

        return count, f"Se eliminaron {count} descargas de la lista."

    def _fill_available_worker_slots(self):
        while (
            len(self.active_workers)
            < self.max_concurrent_downloads
        ):
            session = self._take_next_pending_session()

            if session is None:
                break

            self._start_session(session)

        self._check_queue_finished()

    def _take_next_pending_session(
        self,
    ) -> DownloadSession | None:
        while self.queue:
            session_id = self.queue.pop(0)
            session = self._get_session(session_id)

            if session is None:
                continue

            if session.status != DownloadStatus.PENDING:
                continue

            if self.is_session_active(session_id):
                continue

            return session

        return None

    def _start_session(self, session: DownloadSession):
        session.start()
        self._emit_session_updated(session)

        worker = DownloadWorker(session.options)
        self.active_workers[session.id] = worker

        worker.progress.connect(
            lambda percent, speed, session_id=session.id:
            self._on_progress(session_id, percent, speed)
        )
        worker.success.connect(
            lambda message, session_id=session.id:
            self._on_success(session_id, message)
        )
        worker.error.connect(
            lambda message, session_id=session.id:
            self._on_error(session_id, message)
        )
        worker.cancelled.connect(
            lambda session_id=session.id:
            self._on_cancelled(session_id)
        )
        worker.finished.connect(
            lambda session_id=session.id:
            self._on_worker_finished(session_id)
        )

        worker.start()

    def _on_progress(
        self,
        session_id: str,
        percent: int,
        speed: str,
    ):
        session = self._get_session(session_id)

        if (
            session is None
            or session.status != DownloadStatus.DOWNLOADING
        ):
            return

        session.update_progress(percent, speed)
        self._emit_session_updated(session)

    def _on_success(
        self,
        session_id: str,
        message: str,
    ):
        session = self._get_session(session_id)

        if (
            session is None
            or session.status != DownloadStatus.DOWNLOADING
        ):
            return

        session.complete()
        self._emit_session_updated(session)

    def _on_error(
        self,
        session_id: str,
        message: str,
    ):
        session = self._get_session(session_id)

        if (
            session is None
            or session.status != DownloadStatus.DOWNLOADING
        ):
            return

        session.fail(message)
        self._emit_session_updated(session)

    def _on_cancelled(self, session_id: str):
        session = self._get_session(session_id)

        if session is None:
            return

        if session.status != DownloadStatus.CANCELLED:
            session.cancel()
            self._emit_session_updated(session)

    def _on_worker_finished(self, session_id: str):
        worker = self.active_workers.pop(session_id, None)

        if worker is not None:
            worker.deleteLater()

        self._fill_available_worker_slots()

    def _get_session(
        self,
        session_id: str,
    ) -> DownloadSession | None:
        return self.sessions.get(session_id)

    def _emit_session_updated(
        self,
        session: DownloadSession,
    ):
        self.session_updated.emit(session)

    def _remove_from_queue(self, session_id: str):
        self.queue = [
            queued_id
            for queued_id in self.queue
            if queued_id != session_id
        ]

    def _has_pending_sessions(self) -> bool:
        for session_id in self.queue:
            session = self._get_session(session_id)

            if (
                session is not None
                and session.status == DownloadStatus.PENDING
            ):
                return True

        return False

    def _check_queue_finished(self):
        has_pending = self._has_pending_sessions()
        has_active = bool(self.active_workers)

        if has_pending or has_active:
            return

        if not self._queue_was_active:
            return

        self._queue_was_active = False
        self.queue_finished.emit()
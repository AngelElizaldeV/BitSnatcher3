from app.models.download_session import DownloadSession


class DownloadQueue:

    def __init__(self):

        self.sessions: list[DownloadSession] = []

    def add(self, session: DownloadSession):
        self.sessions.append(session)

    def remove(self, session: DownloadSession):
        self.sessions.remove(session)

    def clear(self):
        self.sessions.clear()

    def get_next(self):

        for session in self.sessions:

            if session.progress < 100:

                return session

        return None

    def pending(self):

        return [
            s for s in self.sessions
            if s.progress < 100
        ]

    def completed(self):

        return [
            s for s in self.sessions
            if s.progress == 100
        ]
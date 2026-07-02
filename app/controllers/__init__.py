from PyQt6.QtCore import QObject


class MainController(QObject):

    def __init__(self, window):
        super().__init__()

        self.window = window

    def analyze(self):
        pass

    def download(self):
        pass

    def load_thumbnail(self):
        pass
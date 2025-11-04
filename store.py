from PyQt6.QtCore import QObject, pyqtSignal

class Store(QObject):
    state_changed = pyqtSignal(dict)

    def __init__(self, initial_state, reducer):
        super().__init__()
        self._state = initial_state
        self._reducer = reducer

    def get_state(self):
        return self._state

    def dispatch(self, action):
        new_state = self._reducer(self._state, action)
        if new_state != self._state:
            self._state = new_state
            self.state_changed.emit(self._state)

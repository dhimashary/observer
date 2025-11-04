from PyQt6.QtWidgets import QWidget, QLabel, QVBoxLayout

class StatsView(QWidget):
    def __init__(self, store):
        super().__init__()
        self.store = store
        self.label = QLabel()

        layout = QVBoxLayout()
        layout.addWidget(self.label)
        self.setLayout(layout)

        # Subscribe with a different reaction
        self.store.state_changed.connect(self.render)
        self.render(self.store.get_state())

    def render(self, state):
        print(state, "<-- from StatsView")  # Log the current state for debugging
        self.label.setText(f"You have clicked {state['count']} times.")

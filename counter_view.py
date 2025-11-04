from PyQt6.QtWidgets import QWidget, QVBoxLayout, QPushButton, QLabel

class CounterView(QWidget):
    def __init__(self, store):
        super().__init__()
        self.store = store
        self.label = QLabel()
        self.inc_button = QPushButton("Increment")
        self.reset_button = QPushButton("Reset")

        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.inc_button)
        layout.addWidget(self.reset_button)
        self.setLayout(layout)

        # Subscribe to store
        self.store.state_changed.connect(self.render)
        self.inc_button.clicked.connect(lambda: self.store.dispatch({"type": "INCREMENT"}))
        self.reset_button.clicked.connect(lambda: self.store.dispatch({"type": "RESET"}))

        self.render(self.store.get_state())

    def render(self, state):
        print(state, "<-- from CounterView")  # Log the current state for debugging
        self.label.setText(f"Count: {state['count']}")

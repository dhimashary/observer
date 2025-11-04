from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout
from store import Store
from reducer import counter_reducer
from counter_view import CounterView
from stats_view import StatsView
import sys

if __name__ == "__main__":
    app = QApplication(sys.argv)
    store = Store({"count": 0}, counter_reducer)

    main_window = QMainWindow()
    container = QWidget()
    layout = QHBoxLayout(container)

    counter_view = CounterView(store)
    stats_view = StatsView(store)

    layout.addWidget(counter_view)
    layout.addWidget(stats_view)
    main_window.setCentralWidget(container)
    main_window.show()

    sys.exit(app.exec())

from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QPushButton, QLabel
from PyQt6.QtCore import QObject, pyqtSignal
import sys

# Current approach - NO selector optimization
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

# Enhanced Store with selector optimization
class OptimizedStore(QObject):
    state_changed = pyqtSignal(dict)

    def __init__(self, initial_state, reducer):
        super().__init__()
        self._state = initial_state
        self._reducer = reducer
        self._subscriptions = []  # Track what each subscriber cares about

    def get_state(self):
        return self._state

    def subscribe(self, selector, callback):
        """Subscribe to only specific parts of state"""
        subscription = {
            'selector': selector,
            'callback': callback,
            'last_value': selector(self._state)
        }
        self._subscriptions.append(subscription)
        return subscription

    def dispatch(self, action):
        old_state = self._state
        new_state = self._reducer(self._state, action)
        
        if new_state != old_state:
            self._state = new_state
            
            # Only notify subscribers whose selected data actually changed
            for sub in self._subscriptions:
                old_value = sub['last_value']
                new_value = sub['selector'](new_state)
                
                if new_value != old_value:
                    sub['last_value'] = new_value
                    sub['callback'](new_state)

# Selectors - functions that extract specific data from state
def select_count(state):
    return state.get('count', 0)

def select_user_name(state):
    return state.get('user', {}).get('name', '')

def select_theme(state):
    return state.get('ui', {}).get('theme', 'light')

# Enhanced reducer that handles multiple concerns
def app_reducer(state, action):
    if action["type"] == "INCREMENT":
        return {**state, "count": state["count"] + 1}
    elif action["type"] == "SET_USER_NAME":
        user = state.get('user', {})
        return {**state, "user": {**user, "name": action["name"]}}
    elif action["type"] == "CHANGE_THEME":
        ui = state.get('ui', {})
        return {**state, "ui": {**ui, "theme": action["theme"]}}
    return state

# Views that only care about specific data
class CounterView(QWidget):
    def __init__(self, store):
        super().__init__()
        self.store = store
        self.render_count = 0
        
        self.label = QLabel()
        self.count_label = QLabel("Renders: 0")
        self.inc_button = QPushButton("Increment Count")
        
        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.count_label)
        layout.addWidget(self.inc_button)
        self.setLayout(layout)
        
        # Only subscribe to count changes
        if hasattr(store, 'subscribe'):
            store.subscribe(select_count, self.render)
        else:
            store.state_changed.connect(self.render)
            
        self.inc_button.clicked.connect(lambda: store.dispatch({"type": "INCREMENT"}))
        self.render(store.get_state())

    def render(self, state):
        self.render_count += 1
        count = select_count(state)
        self.label.setText(f"Count: {count}")
        self.count_label.setText(f"Renders: {self.render_count}")
        print(f"CounterView rendered (#{self.render_count}) - Count: {count}")

class UserView(QWidget):
    def __init__(self, store):
        super().__init__()
        self.store = store
        self.render_count = 0
        
        self.label = QLabel()
        self.count_label = QLabel("Renders: 0")
        self.name_button = QPushButton("Change Name")
        
        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.count_label)
        layout.addWidget(self.name_button)
        self.setLayout(layout)
        
        # Only subscribe to user name changes
        if hasattr(store, 'subscribe'):
            store.subscribe(select_user_name, self.render)
        else:
            store.state_changed.connect(self.render)
            
        self.name_button.clicked.connect(lambda: store.dispatch({
            "type": "SET_USER_NAME", 
            "name": f"User{self.render_count}"
        }))
        self.render(store.get_state())

    def render(self, state):
        self.render_count += 1
        name = select_user_name(state)
        self.label.setText(f"User: {name or 'Anonymous'}")
        self.count_label.setText(f"Renders: {self.render_count}")
        print(f"UserView rendered (#{self.render_count}) - Name: {name}")

class ThemeView(QWidget):
    def __init__(self, store):
        super().__init__()
        self.store = store
        self.render_count = 0
        
        self.label = QLabel()
        self.count_label = QLabel("Renders: 0")
        self.theme_button = QPushButton("Toggle Theme")
        
        layout = QVBoxLayout()
        layout.addWidget(self.label)
        layout.addWidget(self.count_label)
        layout.addWidget(self.theme_button)
        self.setLayout(layout)
        
        # Only subscribe to theme changes
        if hasattr(store, 'subscribe'):
            store.subscribe(select_theme, self.render)
        else:
            store.state_changed.connect(self.render)
            
        self.theme_button.clicked.connect(lambda: store.dispatch({
            "type": "CHANGE_THEME", 
            "theme": "dark" if select_theme(store.get_state()) == "light" else "light"
        }))
        self.render(store.get_state())

    def render(self, state):
        self.render_count += 1
        theme = select_theme(state)
        self.label.setText(f"Theme: {theme}")
        self.count_label.setText(f"Renders: {self.render_count}")
        print(f"ThemeView rendered (#{self.render_count}) - Theme: {theme}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # Initial state with multiple concerns
    initial_state = {
        "count": 0,
        "user": {"name": ""},
        "ui": {"theme": "light"}
    }
    
    print("=== Testing REGULAR Store (no optimization) ===")
    regular_store = Store(initial_state.copy(), app_reducer)
    
    window1 = QMainWindow()
    container1 = QWidget()
    layout1 = QVBoxLayout(container1)
    
    counter1 = CounterView(regular_store)
    user1 = UserView(regular_store)
    theme1 = ThemeView(regular_store)
    
    layout1.addWidget(QLabel("REGULAR STORE - All views re-render on ANY change"))
    layout1.addWidget(counter1)
    layout1.addWidget(user1)
    layout1.addWidget(theme1)
    
    window1.setCentralWidget(container1)
    window1.setWindowTitle("Regular Store")
    window1.move(100, 100)
    window1.show()
    
    print("\n=== Testing OPTIMIZED Store (with selectors) ===")
    optimized_store = OptimizedStore(initial_state.copy(), app_reducer)
    
    window2 = QMainWindow()
    container2 = QWidget()
    layout2 = QVBoxLayout(container2)
    
    counter2 = CounterView(optimized_store)
    user2 = UserView(optimized_store)
    theme2 = ThemeView(optimized_store)
    
    layout2.addWidget(QLabel("OPTIMIZED STORE - Views only re-render when their data changes"))
    layout2.addWidget(counter2)
    layout2.addWidget(user2)
    layout2.addWidget(theme2)
    
    window2.setCentralWidget(container2)
    window2.setWindowTitle("Optimized Store")
    window2.move(600, 100)
    window2.show()
    
    print("\nTry clicking buttons in both windows and watch the render counts!")
    print("In the regular store, ALL views re-render on ANY change.")
    print("In the optimized store, only views that care about the changed data re-render.")
    
    sys.exit(app.exec())

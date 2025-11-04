import time
from PyQt6.QtCore import QObject, pyqtSignal
from PyQt6.QtWidgets import QApplication
import sys

class DirectCallExample:
    def __init__(self):
        self.callbacks = []
    
    def add_callback(self, callback):
        self.callbacks.append(callback)
    
    def notify(self, data):
        for callback in self.callbacks:
            callback(data)

class SignalExample(QObject):
    data_changed = pyqtSignal(dict)
    
    def __init__(self):
        super().__init__()
    
    def notify(self, data):
        self.data_changed.emit(data)

def dummy_callback(data):
    # Simulate some work
    pass

def benchmark_direct_calls(iterations=10000):
    direct = DirectCallExample()
    
    # Add 5 callbacks (similar to your app having multiple views)
    for i in range(5):
        direct.add_callback(dummy_callback)
    
    data = {"count": 0}
    
    start = time.perf_counter()
    for i in range(iterations):
        data["count"] = i
        direct.notify(data)
    end = time.perf_counter()
    
    return end - start

def benchmark_signals(iterations=10000):
    app = QApplication.instance() or QApplication(sys.argv)
    
    signal_obj = SignalExample()
    
    # Connect 5 slots (similar to your app having multiple views)
    for i in range(5):
        signal_obj.data_changed.connect(dummy_callback)
    
    data = {"count": 0}
    
    start = time.perf_counter()
    for i in range(iterations):
        data["count"] = i
        signal_obj.notify(data)
    end = time.perf_counter()
    
    return end - start

if __name__ == "__main__":
    print("Benchmarking Qt Signals vs Direct Function Calls")
    print("=" * 50)
    
    iterations = 10000
    
    # Benchmark direct calls
    direct_time = benchmark_direct_calls(iterations)
    print(f"Direct calls: {direct_time:.4f} seconds")
    
    # Benchmark signals
    signal_time = benchmark_signals(iterations)
    print(f"Qt signals: {signal_time:.4f} seconds")
    
    # Calculate overhead
    overhead = ((signal_time - direct_time) / direct_time) * 100
    print(f"Signal overhead: {overhead:.1f}%")
    print(f"Per operation overhead: {(signal_time - direct_time) / iterations * 1000000:.2f} microseconds")

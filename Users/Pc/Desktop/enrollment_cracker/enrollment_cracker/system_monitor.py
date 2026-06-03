# enrollment_cracker/system_monitor.py
"""
Dynamic system monitoring for auto-tuning concurrency.
Monitors CPU, RAM, and adjusts attacker concurrency in real-time.
"""
import os
import time
import threading
import platform

try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False


class SystemMonitor:
    """Monitors system resources and dynamically adjusts concurrency."""

    def __init__(self, min_concurrency=300, max_concurrency=30000, update_interval=2):
        self.min_concurrency = min_concurrency
        self.max_concurrency = 2000 # Increased cap for maximum speed 
        self.update_interval = update_interval
        self.current_concurrency = self._calculate_base_concurrency()
        self._stop_event = threading.Event()
        self._thread = None
        self._callback = None  # Called when concurrency changes
        self._lock = threading.Lock()
        self._error_pressure = 0.0  # Range 0.0 to 1.0 (1.0 = stop or min)

        # System info
        self.cpu_count = os.cpu_count() or 4
        self.total_ram_gb = self._get_total_ram()

    def _get_total_ram(self) -> float:
        if HAS_PSUTIL:
            return psutil.virtual_memory().total / (1024 ** 3)
        return 8.0  # Default assumption

    def _calculate_base_concurrency(self) -> int:
        """Calculate initial concurrency based on system specs."""
        cpu_count = os.cpu_count() or 4
        if HAS_PSUTIL:
            ram_gb = psutil.virtual_memory().total / (1024 ** 3)
        else:
            ram_gb = 8.0

        # STABLE MODE: Balanced multipliers for home networks
        cpu_based = cpu_count * 12 # 12 connections per core (standard aiohttp balance)
        ram_based = int(ram_gb * 8)   # 8 connections per GB RAM
        base = min(cpu_based, ram_based)
        return max(self.min_concurrency, min(base, self.max_concurrency))

    def _get_system_load(self) -> dict:
        """Get current system load metrics."""
        if not HAS_PSUTIL:
            return {'cpu_percent': 50.0, 'ram_percent': 50.0, 'available_ram_gb': 4.0}

        cpu = psutil.cpu_percent(interval=1)
        mem = psutil.virtual_memory()
        return {
            'cpu_percent': cpu,
            'ram_percent': mem.percent,
            'available_ram_gb': mem.available / (1024 ** 3),
        }

    def _calculate_optimal_concurrency(self) -> int:
        """Calculate optimal concurrency based on current system load."""
        load = self._get_system_load()
        cpu_free = max(0, 100 - load['cpu_percent']) / 100.0
        ram_free = max(0, 100 - load['ram_percent']) / 100.0

        # Use the more constrained resource
        available_factor = min(cpu_free, ram_free)

        # Target: use up to 95% of available resources (EXTREME MODE)
        target_factor = available_factor * 0.95

        # Factor in Error Pressure
        with self._lock:
            pressure = self._error_pressure
            # Reduce pressure slowly in every calculation cycle
            self._error_pressure = max(0, self._error_pressure - 0.05)
        
        # EXTREME MODE: Concurrency reduction factor: 0 pressure = 1.0, 1.0 pressure = 0.9 (Only 10% reduction)
        backoff_factor = 1.0 - (pressure * 0.1)

        base = self._calculate_base_concurrency()
        optimal = int(base * max(0.1, target_factor * backoff_factor))

        return max(self.min_concurrency, min(optimal, self.max_concurrency))

    def add_error_pressure(self, amount: float = 0.1):
        """Increase error pressure (reduce concurrency)."""
        with self._lock:
            self._error_pressure = min(1.0, self._error_pressure + amount)

    def improve_pressure(self, amount: float = 0.01):
        """Manually reduce error pressure (increase concurrency)."""
        with self._lock:
            self._error_pressure = max(0, self._error_pressure - amount)

    def _monitor_loop(self):
        """Background monitoring loop."""
        while not self._stop_event.is_set():
            try:
                new_concurrency = self._calculate_optimal_concurrency()

                with self._lock:
                    old = self.current_concurrency
                    # Smooth adjustment: don't change more than 50% at once (was 30%)
                    if new_concurrency > old:
                        self.current_concurrency = min(new_concurrency, int(old * 1.5))
                    elif new_concurrency < old:
                        self.current_concurrency = max(new_concurrency, int(old * 0.7))

                    if self.current_concurrency != old and self._callback:
                        self._callback(self.current_concurrency)

            except Exception:
                pass

            self._stop_event.wait(self.update_interval)

    def start(self, callback=None):
        """Start the background monitoring thread."""
        self._callback = callback
        self._thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self._thread.start()

    def stop(self):
        """Stop the monitoring thread."""
        self._stop_event.set()
        if self._thread:
            self._thread.join(timeout=2)

    def get_concurrency(self) -> int:
        """Thread-safe get current optimal concurrency."""
        with self._lock:
            return self.current_concurrency

    def get_system_info(self) -> dict:
        """Get system specs for display."""
        info = {
            'os': platform.system(),
            'cpu_cores': self.cpu_count,
            'ram_total_gb': round(self.total_ram_gb, 1),
            'base_concurrency': self._calculate_base_concurrency(),
        }
        if HAS_PSUTIL:
            load = self._get_system_load()
            info.update(load)
        return info

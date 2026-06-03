# enrollment_cracker/logger.py
"""
Comprehensive Error Logging with Aggregation.
Logs ALL errors immediately to files, with aggregated console output.
"""
import logging
import os
import threading
from datetime import datetime
from typing import Optional, Dict
from collections import defaultdict

# Create logs directory
os.makedirs("logs", exist_ok=True)

# ===== ERROR LOGGER =====
error_logger = logging.getLogger('bruteforce_errors')
error_logger.setLevel(logging.DEBUG)
error_handler = logging.FileHandler('logs/errors.log', encoding='utf-8')
error_handler.setLevel(logging.DEBUG)
error_format = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s')
error_handler.setFormatter(error_format)
error_logger.addHandler(error_handler)

# ===== STATS LOGGER =====
stats_logger = logging.getLogger('stats')
stats_logger.setLevel(logging.INFO)
stats_handler = logging.FileHandler('logs/stats.log', encoding='utf-8')
stats_handler.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
stats_logger.addHandler(stats_handler)

# ===== PROXY ERROR LOGGER =====
proxy_logger = logging.getLogger('proxy_errors')
proxy_logger.setLevel(logging.DEBUG)
proxy_handler = logging.FileHandler('logs/proxy_errors.log', encoding='utf-8')
proxy_handler.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
proxy_logger.addHandler(proxy_handler)

# ===== API RESPONSE LOGGER =====
api_logger = logging.getLogger('api_responses')
api_logger.setLevel(logging.DEBUG)
api_handler = logging.FileHandler('logs/api_responses.log', encoding='utf-8')
api_handler.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
api_logger.addHandler(api_handler)

# ===== PROXY STATE LOGGERS =====
working_log = logging.getLogger('proxy_working')
working_log.setLevel(logging.INFO)
working_handler = logging.FileHandler('logs/working.log', encoding='utf-8')
working_handler.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
working_log.addHandler(working_handler)

dead_log = logging.getLogger('proxy_dead')
dead_log.setLevel(logging.INFO)
dead_handler = logging.FileHandler('logs/dead.log', encoding='utf-8')
dead_handler.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
dead_log.addHandler(dead_handler)

blacklisted_log = logging.getLogger('proxy_blacklisted')
blacklisted_log.setLevel(logging.INFO)
blacklisted_handler = logging.FileHandler('logs/blacklisted.log', encoding='utf-8')
blacklisted_handler.setFormatter(logging.Formatter('%(asctime)s | %(message)s'))
blacklisted_log.addHandler(blacklisted_handler)

# Lock for thread-safe logging
_log_lock = threading.Lock()


class ErrorAggregator:
    """
    Aggregates repeated errors and logs them with count.
    Now flushes every 10 seconds for faster visibility.
    """
    
    def __init__(self, flush_interval: int = 10):
        self.lock = threading.Lock()
        self.error_counts: Dict[str, int] = defaultdict(int)
        self.last_flush = datetime.now()
        self.flush_interval = flush_interval
    
    def add_error(self, error_type: str, message: str):
        """Add an error to the aggregator."""
        key = f"[{error_type}] {message[:150]}"
        with self.lock:
            self.error_counts[key] += 1
            
            now = datetime.now()
            if (now - self.last_flush).seconds >= self.flush_interval:
                self._flush()
                self.last_flush = now
    
    def _flush(self):
        """Flush aggregated errors to log file."""
        if not self.error_counts:
            return
        
        for error_key, count in sorted(self.error_counts.items(), key=lambda x: -x[1]):
            if count > 1:
                error_logger.error(f"{error_key} (x{count})")
            else:
                error_logger.error(error_key)
        
        # Force flush the handler
        error_handler.flush()
        self.error_counts.clear()
    
    def flush_now(self):
        """Force flush errors."""
        with self.lock:
            self._flush()
    
    def get_summary(self) -> Dict[str, int]:
        """Get current error summary."""
        with self.lock:
            return dict(self.error_counts)


# Global error aggregator (flush every 10 seconds)
error_aggregator = ErrorAggregator(flush_interval=10)


# ===== ASYNC LOGGER THREAD =====
_log_queue = __import__('queue').Queue()

def _logger_worker():
    while True:
        try:
            item = _log_queue.get()
            if item == 'STOP': break
            target, msg = item
            
            if target == 'api':
                api_logger.debug(msg)
                api_handler.flush()
            elif target == 'error':
                error_logger.error(msg)
                error_handler.flush()
            elif target == 'proxy':
                proxy_logger.error(msg)
                proxy_handler.flush()
            elif target == 'stats':
                stats_logger.info(msg)
                stats_handler.flush()
            
            _log_queue.task_done()
        except:
            pass

_log_thread = threading.Thread(target=_logger_worker, daemon=True)
_log_thread.start()

def log_error(error_type: str, message: str, details: Optional[str] = None):
    """Log an error (Aggregated & Offloaded)."""
    full_msg = message
    if details: full_msg += f" | {details}"
    error_aggregator.add_error(error_type, full_msg)

def log_proxy_error(proxy: str, error: str):
    """Log a proxy-specific error (Offloaded)."""
    msg = f"Proxy: {proxy} | {error[:200]}"
    _log_queue.put(('proxy', msg))

def log_timeout(endpoint: str, timeout: float, proxy: Optional[str] = None):
    """Log a timeout error (Aggregated)."""
    error_aggregator.add_error("Timeout", f"{timeout}s timeout | {endpoint[:50]}")


def log_info(category: str, subcategory: str, message: str):
    """Log an informational message."""
    msg = f"[{category}] {subcategory}: {message}"
    print(f"  ℹ️  {msg}")
    with _log_lock:
        stats_logger.info(msg)
        stats_handler.flush()


def log_viewstate_error(error: str):
    """Log ViewState-related errors (aggregated)."""
    error_aggregator.add_error("ViewState", error[:80])


def log_api_response(phone: str, card: str, expiry: str, status_code: int, response_body: str):
    """Log every API response for debugging (Offloaded)."""
    msg = f"Phone:{phone} | Card:{card} | Exp:{expiry} | HTTP:{status_code} | Body:{response_body[:500]}"
    _log_queue.put(('api', msg))


def log_success(phone: str, card: str, expiry: str, text: Optional[str] = None):
    """Log a successful enrollment discovery."""
    msg = f"FOUND: {phone} | {card} | {expiry}"
    if text: msg += f" | Response: {text[:500]}"
    _log_queue.put(('error', msg))
    
    # Fast write for hits
    try:
        with open("logs/success.txt", "a", encoding='utf-8') as f:
            f.write(f"{datetime.now().isoformat()} | {phone}|{card}|{expiry}\n")
    except:
        pass

def log_proxy_event(proxy: str, state: str):
    """Log a proxy state transition (Working, Dead, Blacklisted)."""
    msg = f"{state.upper()} | {proxy}"
    if state.lower() == 'working':
        working_log.info(msg)
        working_handler.flush()
    elif state.lower() == 'dead':
        dead_log.info(msg)
        dead_handler.flush()
    elif state.lower() == 'blacklisted':
        blacklisted_log.info(msg)
        blacklisted_handler.flush()


def log_stats(requests: int, rps: float, proxy_errors: int, elapsed: float, vs_hit_rate: float):
    """Log current statistics."""
    with _log_lock:
        msg = f"Req: {requests:,} | RPS: {rps:.1f} | ProxyErr: {proxy_errors} | Time: {elapsed:.0f}s"
        if vs_hit_rate > 0:
            msg += f" | VS_Hit: {vs_hit_rate:.0f}%"
            
        stats_logger.info(msg)
        stats_handler.flush()
        
        # Also flush aggregated errors
        error_aggregator.flush_now()


def clear_logs():
    """Clear all log files."""
    for log_file in ['logs/errors.log', 'logs/proxy_errors.log', 'logs/stats.log', 'logs/api_responses.log']:
        try:
            open(log_file, 'w').close()
        except:
            pass


class ErrorCounter:
    """Thread-safe error counter for real-time monitoring."""
    
    def __init__(self):
        self.lock = threading.Lock()
        self.counts = {
            'timeout': 0,
            'proxy': 0,
            'viewstate': 0,
            'connection': 0,
            'other': 0
        }
    
    def increment(self, error_type: str):
        with self.lock:
            if error_type in self.counts:
                self.counts[error_type] += 1
            else:
                self.counts['other'] += 1
    
    def get_counts(self):
        with self.lock:
            return self.counts.copy()
    
    def reset(self):
        with self.lock:
            for key in self.counts:
                self.counts[key] = 0


# Global error counter
error_counter = ErrorCounter()

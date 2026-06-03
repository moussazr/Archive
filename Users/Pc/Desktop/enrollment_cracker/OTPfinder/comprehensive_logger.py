#!/usr/bin/env python3
"""
Comprehensive Logger
Captures ALL hidden logs and saves them to the logs folder
"""
import os
import sys
import time
import json
import logging
from datetime import datetime
from io import StringIO

class ComprehensiveLogger:
    """Captures all output including stdout, stderr, and hidden logs."""
    
    def __init__(self, log_dir="logs"):
        self.log_dir = log_dir
        os.makedirs(log_dir, exist_ok=True)
        
        # Create log files
        self.stdout_log = os.path.join(log_dir, "stdout.log")
        self.stderr_log = os.path.join(log_dir, "stderr.log")
        self.combined_log = os.path.join(log_dir, "combined.log")
        self.debug_log = os.path.join(log_dir, "debug.log")
        
        # Original streams
        self.original_stdout = sys.stdout
        self.original_stderr = sys.stderr
        
        # Setup logging
        self.setup_logging()
    
    def setup_logging(self):
        """Setup comprehensive logging."""
        # Root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(logging.DEBUG)
        
        # Debug file handler
        debug_handler = logging.FileHandler(self.debug_log, encoding='utf-8')
        debug_handler.setLevel(logging.DEBUG)
        debug_formatter = logging.Formatter(
            '%(asctime)s | %(name)s | %(levelname)s | %(message)s'
        )
        debug_handler.setFormatter(debug_formatter)
        root_logger.addHandler(debug_handler)
        
        # Combined file handler
        combined_handler = logging.FileHandler(self.combined_log, encoding='utf-8')
        combined_handler.setLevel(logging.INFO)
        combined_handler.setFormatter(debug_formatter)
        root_logger.addHandler(combined_handler)
    
    def start_capture(self):
        """Start capturing stdout and stderr."""
        sys.stdout = TeeOutput(self.original_stdout, self.stdout_log)
        sys.stderr = TeeOutput(self.original_stderr, self.stderr_log)
        
        print(f"[ComprehensiveLogger] Started capturing all output to {self.log_dir}/")
    
    def stop_capture(self):
        """Stop capturing and restore original streams."""
        sys.stdout = self.original_stdout
        sys.stderr = self.original_stderr
        
        print(f"[ComprehensiveLogger] Stopped capturing output")
    
    def log_system_info(self):
        """Log system information."""
        info_file = os.path.join(self.log_dir, "system_info.json")
        
        info = {
            'timestamp': datetime.now().isoformat(),
            'platform': sys.platform,
            'python_version': sys.version,
            'cwd': os.getcwd(),
            'env_vars': {k: v for k, v in os.environ.items() if 'TOKEN' not in k and 'PASSWORD' not in k}
        }
        
        with open(info_file, 'w') as f:
            json.dump(info, f, indent=2)
    
    def create_summary(self):
        """Create a summary of all logs."""
        summary_file = os.path.join(self.log_dir, "summary.txt")
        
        with open(summary_file, 'w') as f:
            f.write(f"Log Summary - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")
            
            # List all log files
            f.write("Log Files:\n")
            for filename in sorted(os.listdir(self.log_dir)):
                filepath = os.path.join(self.log_dir, filename)
                if os.path.isfile(filepath):
                    size = os.path.getsize(filepath)
                    f.write(f"  - {filename}: {size:,} bytes\n")
            
            f.write("\n" + "=" * 60 + "\n\n")
            
            # Count lines in each log
            f.write("Line Counts:\n")
            for filename in ['stdout.log', 'stderr.log', 'errors.log', 'api_responses.log', 'stats.log']:
                filepath = os.path.join(self.log_dir, filename)
                if os.path.exists(filepath):
                    try:
                        with open(filepath, 'r') as lf:
                            lines = len(lf.readlines())
                        f.write(f"  - {filename}: {lines:,} lines\n")
                    except:
                        pass


class TeeOutput:
    """Tee output to both console and file."""
    
    def __init__(self, original_stream, log_file):
        self.original_stream = original_stream
        self.log_file = log_file
        self.buffer = []
    
    def write(self, message):
        # Write to original stream
        self.original_stream.write(message)
        
        # Write to log file
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(message)
        except:
            pass
    
    def flush(self):
        self.original_stream.flush()
    
    def isatty(self):
        return self.original_stream.isatty()


# Global logger instance
_comprehensive_logger = None

def start_comprehensive_logging():
    """Start comprehensive logging."""
    global _comprehensive_logger
    if _comprehensive_logger is None:
        _comprehensive_logger = ComprehensiveLogger()
        _comprehensive_logger.start_capture()
        _comprehensive_logger.log_system_info()
    return _comprehensive_logger

def stop_comprehensive_logging():
    """Stop comprehensive logging."""
    global _comprehensive_logger
    if _comprehensive_logger:
        _comprehensive_logger.create_summary()
        _comprehensive_logger.stop_capture()

if __name__ == "__main__":
    logger = start_comprehensive_logging()
    print("Testing comprehensive logger...")
    print("This should appear in both console and logs/stdout.log")
    logging.info("This is an info message")
    logging.debug("This is a debug message")
    logging.error("This is an error message")
    stop_comprehensive_logging()

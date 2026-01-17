import logging
import json
import sys
from pathlib import Path
from logging.handlers import RotatingFileHandler
from datetime import datetime
from typing import Optional, Dict, Any

from core.config import settings

class StructuredLogger:
    def __init__(self, name: str, log_file: Optional[Path] = None):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(settings.LOG_LEVEL)
        self.logger.propagate = False

        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )

        # Console Handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

        # File Handler
        if log_file:
            log_file.parent.mkdir(parents=True, exist_ok=True)
            file_handler = RotatingFileHandler(
                log_file, maxBytes=10*1024*1024, backupCount=5
            )
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

    def _log_json(self, level: int, msg: str, extra: Dict[str, Any]):
        payload = {
            "timestamp": datetime.now().isoformat(),
            "level": logging.getLevelName(level),
            "logger": self.logger.name,
            "message": msg,
            **extra
        }
        self.logger.log(level, json.dumps(payload))

    def debug(self, msg: str, **kwargs):
        self._log_json(logging.DEBUG, msg, kwargs)

    def info(self, msg: str, **kwargs):
        self._log_json(logging.INFO, msg, kwargs)

    def warning(self, msg: str, **kwargs):
        self._log_json(logging.WARNING, msg, kwargs)

    def error(self, msg: str, **kwargs):
        self._log_json(logging.ERROR, msg, kwargs)

    def critical(self, msg: str, **kwargs):
        self._log_json(logging.CRITICAL, msg, kwargs)

# Global Error Handler Registry
class ErrorHandler:
    def __init__(self):
        self.loggers: Dict[str, StructuredLogger] = {}
        self.base_log_dir = settings.BASE_DIR / "logs"
        self.base_log_dir.mkdir(exist_ok=True)

    def get_logger(self, name: str) -> StructuredLogger:
        if name not in self.loggers:
            log_file = self.base_log_dir / f"{name}.log"
            self.loggers[name] = StructuredLogger(name, log_file)
        return self.loggers[name]

error_handler = ErrorHandler()

def get_logger(name: str) -> StructuredLogger:
    return error_handler.get_logger(name)

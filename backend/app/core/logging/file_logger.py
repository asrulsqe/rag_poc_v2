"""
File logger implementation using standard Python logging.
"""

import logging
import os
from logging.handlers import RotatingFileHandler, TimedRotatingFileHandler
from typing import Any

from .base import BaseLogger


class FileLogger(BaseLogger):
    """File logger provider using Python's logging module."""
    
    def __init__(
        self,
        level: str = "INFO",
        log_file: str = "logs/app.log",
        rotation: str = "10 MB",
        retention: str = "7 days",
        **kwargs: Any
    ):
        super().__init__(level, **kwargs)
        self.log_file = log_file
        self.rotation = rotation
        self.retention = retention
        self._logger = logging.getLogger("rag_system")
        self.configure()
    
    def _parse_size(self, size_str: str) -> int:
        """Parse size string like '10 MB' to bytes."""
        size_str = size_str.strip().upper()
        # Order matters - check longer units first
        units = [("GB", 1024**3), ("MB", 1024**2), ("KB", 1024), ("B", 1)]
        
        for unit, multiplier in units:
            if unit in size_str:
                value = float(size_str.replace(unit, "").strip())
                return int(value * multiplier)
        
        return int(size_str)
    
    def _parse_retention(self, retention_str: str) -> int:
        """Parse retention string like '7 days' to backup count."""
        retention_str = retention_str.strip().lower()
        
        if "day" in retention_str:
            days = int(retention_str.replace("days", "").replace("day", "").strip())
            return days
        
        return 7  # Default to 7 backups
    
    def configure(self) -> None:
        """Configure file logger."""
        # Create logs directory if it doesn't exist
        log_dir = os.path.dirname(self.log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # Set level
        level = getattr(logging, self.level.upper(), logging.INFO)
        self._logger.setLevel(level)
        
        # Clear existing handlers
        self._logger.handlers.clear()
        
        # Create formatter
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s:%(funcName)s:%(lineno)d - %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S"
        )
        
        # Add console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_handler.setFormatter(formatter)
        self._logger.addHandler(console_handler)
        
        # Add file handler with rotation
        max_bytes = self._parse_size(self.rotation)
        backup_count = self._parse_retention(self.retention)
        
        file_handler = RotatingFileHandler(
            self.log_file,
            maxBytes=max_bytes,
            backupCount=backup_count,
        )
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        self._logger.addHandler(file_handler)
    
    def debug(self, message: str, **kwargs: Any) -> None:
        """Log a debug message."""
        self._logger.debug(message, extra=kwargs if kwargs else None)
    
    def info(self, message: str, **kwargs: Any) -> None:
        """Log an info message."""
        self._logger.info(message, extra=kwargs if kwargs else None)
    
    def warning(self, message: str, **kwargs: Any) -> None:
        """Log a warning message."""
        self._logger.warning(message, extra=kwargs if kwargs else None)
    
    def error(self, message: str, **kwargs: Any) -> None:
        """Log an error message."""
        self._logger.error(message, extra=kwargs if kwargs else None)
    
    def critical(self, message: str, **kwargs: Any) -> None:
        """Log a critical message."""
        self._logger.critical(message, extra=kwargs if kwargs else None)
    
    def exception(self, message: str, **kwargs: Any) -> None:
        """Log an exception with traceback."""
        self._logger.exception(message, extra=kwargs if kwargs else None)

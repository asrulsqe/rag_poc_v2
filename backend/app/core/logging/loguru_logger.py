"""
Loguru logger implementation.
"""

import sys
from typing import Any
from loguru import logger

from .base import BaseLogger


class LoguruLogger(BaseLogger):
    """Loguru logger provider."""
    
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
        self._logger = logger
        self.configure()
    
    def configure(self) -> None:
        """Configure loguru logger."""
        # Remove default handler
        self._logger.remove()
        
        # Add console handler with color
        self._logger.add(
            sys.stdout,
            level=self.level,
            format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
            colorize=True,
        )
        
        # Add file handler with rotation
        self._logger.add(
            self.log_file,
            level=self.level,
            format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            rotation=self.rotation,
            retention=self.retention,
            compression="zip",
        )
    
    def debug(self, message: str, **kwargs: Any) -> None:
        """Log a debug message."""
        self._logger.debug(message, **kwargs)
    
    def info(self, message: str, **kwargs: Any) -> None:
        """Log an info message."""
        self._logger.info(message, **kwargs)
    
    def warning(self, message: str, **kwargs: Any) -> None:
        """Log a warning message."""
        self._logger.warning(message, **kwargs)
    
    def error(self, message: str, **kwargs: Any) -> None:
        """Log an error message."""
        self._logger.error(message, **kwargs)
    
    def critical(self, message: str, **kwargs: Any) -> None:
        """Log a critical message."""
        self._logger.critical(message, **kwargs)
    
    def exception(self, message: str, **kwargs: Any) -> None:
        """Log an exception with traceback."""
        self._logger.exception(message, **kwargs)
    
    def bind(self, **kwargs: Any) -> "LoguruLogger":
        """Create a context-bound logger."""
        self._logger = self._logger.bind(**kwargs)
        return self

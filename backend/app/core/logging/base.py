"""
Base logger abstract class.
"""

from abc import ABC, abstractmethod
from typing import Any, Optional


class BaseLogger(ABC):
    """Abstract base class for logger providers."""
    
    def __init__(
        self,
        level: str = "INFO",
        **kwargs: Any
    ):
        self.level = level
        self._kwargs = kwargs
    
    @abstractmethod
    def configure(self) -> None:
        """Configure the logger."""
        pass
    
    @abstractmethod
    def debug(self, message: str, **kwargs: Any) -> None:
        """Log a debug message."""
        pass
    
    @abstractmethod
    def info(self, message: str, **kwargs: Any) -> None:
        """Log an info message."""
        pass
    
    @abstractmethod
    def warning(self, message: str, **kwargs: Any) -> None:
        """Log a warning message."""
        pass
    
    @abstractmethod
    def error(self, message: str, **kwargs: Any) -> None:
        """Log an error message."""
        pass
    
    @abstractmethod
    def critical(self, message: str, **kwargs: Any) -> None:
        """Log a critical message."""
        pass
    
    @abstractmethod
    def exception(self, message: str, **kwargs: Any) -> None:
        """Log an exception with traceback."""
        pass

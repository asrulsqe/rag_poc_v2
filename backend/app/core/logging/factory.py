"""
Logger factory for dependency injection.
"""

from app.config import Settings, LoggerType
from .base import BaseLogger
from .loguru_logger import LoguruLogger
from .file_logger import FileLogger


class LoggerFactory:
    """Factory class for creating logger providers."""
    
    @staticmethod
    def create(settings: Settings) -> BaseLogger:
        """
        Create a logger provider based on settings.
        
        Args:
            settings: Application settings
        
        Returns:
            BaseLogger instance
        """
        logger_type = settings.logger_type
        
        if logger_type == LoggerType.LOGURU:
            return LoguruLogger(
                level=settings.log_level,
                log_file=settings.log_file_path,
                rotation=settings.log_rotation,
                retention=settings.log_retention,
            )
        
        elif logger_type == LoggerType.FILE:
            return FileLogger(
                level=settings.log_level,
                log_file=settings.log_file_path,
                rotation=settings.log_rotation,
                retention=settings.log_retention,
            )
        
        else:
            raise ValueError(f"Unsupported logger type: {logger_type}")

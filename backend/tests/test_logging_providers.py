"""
Tests for logging providers.
"""

import pytest
import os
import tempfile
from unittest.mock import MagicMock, patch

from app.core.logging.base import BaseLogger
from app.core.logging.loguru_logger import LoguruLogger
from app.core.logging.file_logger import FileLogger
from app.core.logging.factory import LoggerFactory
from app.config import Settings, LoggerType


class TestLoguruLogger:
    """Tests for Loguru logger."""
    
    def test_initialization(self):
        """Test Loguru logger initialization."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            logger = LoguruLogger(
                level="DEBUG",
                log_file=log_file,
            )
            
            assert logger.level == "DEBUG"
            assert logger.log_file == log_file
    
    def test_log_methods(self):
        """Test logging methods."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            logger = LoguruLogger(
                level="DEBUG",
                log_file=log_file,
            )
            
            # These should not raise exceptions
            logger.debug("Debug message")
            logger.info("Info message")
            logger.warning("Warning message")
            logger.error("Error message")
            logger.critical("Critical message")
    
    def test_log_file_creation(self):
        """Test that log file is created."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            logger = LoguruLogger(
                level="DEBUG",
                log_file=log_file,
            )
            
            logger.info("Test message")
            
            # File should be created
            assert os.path.exists(log_file)


class TestFileLogger:
    """Tests for file logger."""
    
    def test_initialization(self):
        """Test file logger initialization."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            logger = FileLogger(
                level="INFO",
                log_file=log_file,
            )
            
            assert logger.level == "INFO"
            assert logger.log_file == log_file
    
    def test_log_methods(self):
        """Test logging methods."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            logger = FileLogger(
                level="DEBUG",
                log_file=log_file,
            )
            
            # These should not raise exceptions
            logger.debug("Debug message")
            logger.info("Info message")
            logger.warning("Warning message")
            logger.error("Error message")
            logger.critical("Critical message")
    
    def test_parse_size(self):
        """Test size parsing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            logger = FileLogger(log_file=log_file)
            
            assert logger._parse_size("10 MB") == 10 * 1024 * 1024
            assert logger._parse_size("1 GB") == 1024 * 1024 * 1024
            assert logger._parse_size("100 KB") == 100 * 1024
    
    def test_parse_retention(self):
        """Test retention parsing."""
        with tempfile.TemporaryDirectory() as tmpdir:
            log_file = os.path.join(tmpdir, "test.log")
            logger = FileLogger(log_file=log_file)
            
            assert logger._parse_retention("7 days") == 7
            assert logger._parse_retention("30 days") == 30


class TestLoggerFactory:
    """Tests for logger factory."""
    
    def test_create_loguru_logger(self, test_settings):
        """Test creating Loguru logger."""
        test_settings.logger_type = LoggerType.LOGURU
        
        with tempfile.TemporaryDirectory() as tmpdir:
            test_settings.log_file_path = os.path.join(tmpdir, "test.log")
            logger = LoggerFactory.create(test_settings)
            
            assert isinstance(logger, LoguruLogger)
    
    def test_create_file_logger(self, test_settings):
        """Test creating file logger."""
        test_settings.logger_type = LoggerType.FILE
        
        with tempfile.TemporaryDirectory() as tmpdir:
            test_settings.log_file_path = os.path.join(tmpdir, "test.log")
            logger = LoggerFactory.create(test_settings)
            
            assert isinstance(logger, FileLogger)
    
    def test_invalid_logger_type(self, test_settings):
        """Test invalid logger type raises error."""
        test_settings.logger_type = "invalid"
        
        with pytest.raises(ValueError):
            LoggerFactory.create(test_settings)

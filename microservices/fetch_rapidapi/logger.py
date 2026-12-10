import logging
from logging.handlers import RotatingFileHandler
import os

# Configure and return a logger instance
def get_logger(name):
    logger = logging.getLogger(name)
    if not logger.hasHandlers():
        # Ensure the logs directory exists
        os.makedirs("logs", exist_ok=True)

        # Configure RotatingFileHandler
        log_file = "logs/app.log"
        handler = RotatingFileHandler(log_file, maxBytes=10 * 1024 * 1024, backupCount=10)  # 10 MB per file, 10 backups
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)

        # Add handler to logger
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger

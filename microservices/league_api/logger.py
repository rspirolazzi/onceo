import logging
from logging.handlers import RotatingFileHandler
import os

def get_logger(name):
    logger = logging.getLogger(name)
    if not logger.hasHandlers():
        os.makedirs("logs", exist_ok=True)
        handler = RotatingFileHandler("logs/app.log", maxBytes=10 * 1024 * 1024, backupCount=10)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
    return logger

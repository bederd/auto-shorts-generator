import logging
import sys
import os

def setup_logging(level: str = "INFO", log_dir: str = None):
    root_logger = logging.getLogger()
    
    if root_logger.hasHandlers():
        root_logger.handlers.clear()
        
    root_logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    ch = logging.StreamHandler(sys.stdout)
    ch.setFormatter(formatter)
    root_logger.addHandler(ch)
    
    if log_dir:
        os.makedirs(log_dir, exist_ok=True)
        file_path = os.path.join(log_dir, "app.log")
        fh = logging.FileHandler(file_path)
        fh.setFormatter(formatter)
        root_logger.addHandler(fh)

def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)

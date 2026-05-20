import logging
import os
from logging.handlers import RotatingFileHandler
from rich.logging import RichHandler

def setup_logging(log_file: str = "trading_bot.log", level: int = logging.INFO) -> logging.Logger:
    logger = logging.getLogger("trading_bot")
    logger.setLevel(logging.DEBUG)  
    
    if logger.handlers:
        return logger

    log_dir = os.path.dirname(os.path.abspath(log_file))
    if log_dir and not os.path.exists(log_dir):
        os.makedirs(log_dir, exist_ok=True)

    file_formatter = logging.Formatter(
        "[%(asctime)s] %(levelname)-8s [%(filename)s:%(lineno)d]: %(message)s"
    )
    file_handler = RotatingFileHandler(log_file, maxBytes=10*1024*1024, backupCount=5, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)

    console_handler = RichHandler(
        level=level,
        show_time=True,
        show_path=False,
        rich_tracebacks=True,
        markup=True
    )
    console_handler.setLevel(level)
    logger.addHandler(console_handler)

    logger.debug(f"Logging initialized. File logs directed to: {os.path.abspath(log_file)}")
    return logger

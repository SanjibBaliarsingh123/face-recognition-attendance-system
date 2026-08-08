import logging
import os

os.makedirs("logs", exist_ok=True)


def setup_logger(name, log_file):

    logger = logging.getLogger(name)

    logger.setLevel(logging.INFO)

    if not logger.handlers:

        file_handler = logging.FileHandler(log_file)

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)s | %(message)s"
        )

        file_handler.setFormatter(formatter)

        logger.addHandler(file_handler)

    return logger


register_logger = setup_logger(
    "register_logger",
    "logs/register.log"
)

attendance_logger = setup_logger(
    "attendance_logger",
    "logs/attendance.log"
)
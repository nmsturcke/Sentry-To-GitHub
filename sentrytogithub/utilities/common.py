import logging
import sys

from app.config import Config


class CustomFormatter(logging.Formatter):
    cyan = "\u001B[36m"
    green = "\u001B[32m"
    grey = "\x1b[38;20m"
    yellow = "\x1b[33;20m"
    red = "\x1b[31;20m"
    bold_red = "\x1b[31;1m"
    reset = "\x1b[0m"
    _format = "%(asctime)s - %(name)s (%(filename)s:%(lineno)d) - %(levelname)s - %(message)s "

    FORMATS = {
        logging.DEBUG: cyan + _format + reset,
        logging.INFO: green + _format + reset,
        logging.WARNING: yellow + _format + reset,
        logging.ERROR: red + _format + reset,
        logging.CRITICAL: bold_red + _format + reset,
    }

    def format(self, record):
        log_fmt = self.FORMATS.get(record.levelno)
        formatter = logging.Formatter(log_fmt)
        return formatter.format(record)


def new_logger(
    name: str,
    level: int | str = Config.LOGGING_LEVEL,
) -> logging.Logger:
    """
    Create a new logger with the specified name and level.

    :param name: The name of the logger.
    :type name: str
    :param level: The level of the logger.
    :type level: int
    :param loki: The Loki handler to use, if any.
    :type loki: LokiHandler

    :returns: The logger.
    """

    logger = logging.getLogger(name)
    logger.propagate = True
    logger.setLevel(level)

    debug_handler = logging.StreamHandler(sys.stdout)
    debug_handler.setFormatter(CustomFormatter())
    logger.addHandler(debug_handler)

    return logger


class ServerError(Exception):
    default_message = "An unexpected server error occurred."

    def __init__(self, message: str = ""):
        super().__init__(message or self.default_message)
        self.message = message or self.default_message

    def __str__(self):
        return self.message

    def __repr__(self):
        return f"{self.__class__.__name__}({self.message})"


class NotFound(ServerError):
    default_message = "The requested resource was not found."

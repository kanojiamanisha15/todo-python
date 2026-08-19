import logging      #built in logging module
import sys
from logging.handlers import RotatingFileHandler

LOG_FORMAT = (
    "%(asctime)s | %(levelname)s | %(name)s | "
    "%(filename)s:%(lineno)d | %(message)s"
)

# logging.basicConfig(             #configures logging globally
#     level=logging.INFO,
#     format=LOG_FORMAT,
#     handlers=[
#         logging.StreamHandler(sys.stdout),          #sends logs to the terminal
#         logging.FileHandler("logs/app.log")         #sends logs to app.log file also
#     ]
# )

logger = logging.getLogger("todo_app")          #creates a name for the logger instead of default root logger

#instead of above basicConfig, we can also write code like below:
logger.setLevel(logging.INFO)

formatter = logging.Formatter(LOG_FORMAT)

file_handler = RotatingFileHandler(             #replaces the filehandler above in basicConfig
    "logs/app.log",
    maxBytes=5 * 1024 * 1024,
    backupCount=5
)

file_handler.setFormatter(formatter)

logger.addHandler(file_handler)
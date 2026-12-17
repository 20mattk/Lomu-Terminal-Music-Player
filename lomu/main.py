"""Entry point and CLI argument parsing"""


import logging
from lomu.config.logging_config import setup_logging


logger = logging.getLogger(__name__)


def run() -> None:
    """Run the music player"""
    setup_logging()
    # parse CLI args, start player, etc.

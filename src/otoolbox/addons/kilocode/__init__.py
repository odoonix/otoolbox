"""Adds helps and documents

Resources:
- README.md




"""

import os
import logging
import sys
import dotenv

import typer
# from typing_extensions import Annotated


from otoolbox import env
from otoolbox import utils
from otoolbox.constants import (
    LOG_FILE,
    LOG_FOLDER,
)


###################################################################
# cli
###################################################################
app = typer.Typer()
app.__cli_name__ = "kilocode"


@app.command(name="init")
def command_init():
    """Initialize the kilocode environment"""
    raise "Not supported"

###################################################################
# init
###################################################################


def init(addon):
    """Init the resources for the workspace"""


###################################################################
# Application entry point
# Launch application if called directly
###################################################################
def _main():
    dotenv.load_dotenv()
    app()


if __name__ == "__main__":
    _main()

import pytest
import os


def run_tests():
    pytest.main(["-v", "--tb=short", "sentrytogithub/tests"])


def run_black():
    os.system("black sentrytogithub")


def run_ruff():
    os.system("ruff check --fix sentrytogithub")

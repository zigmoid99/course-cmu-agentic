import sys


def test_python_version():
    assert sys.version_info >= (3, 11)


def test_dependencies_import():
    import bs4  # noqa: F401
    import openai  # noqa: F401
    import requests  # noqa: F401

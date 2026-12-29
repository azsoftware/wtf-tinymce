import pytest


def pytest_addoption(parser):
    parser.addoption("--e2e", action="store_true", help="run the end-to-end browser test (needs Chrome and network)")


def pytest_collection_modifyitems(config, items):
    if config.getoption("--e2e"):
        return
    skip = pytest.mark.skip(reason="browser test; run with --e2e")
    for item in items:
        if "e2e" in item.keywords:
            item.add_marker(skip)

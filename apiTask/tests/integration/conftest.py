import os
import pytest

def pytest_collection_modifyitems(items):
    for item in items:
        if "weather" in item.nodeid and not os.getenv("OPENWEATHER_API_KEY"):
            item.add_marker(pytest.mark.skip(reason="OPENWEATHER_API_KEY not set"))
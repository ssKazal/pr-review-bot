import pathlib

import pytest

FIXTURES = pathlib.Path(__file__).parent / "fixtures"


@pytest.fixture
def load_diff():
    def _load(name: str) -> str:
        return (FIXTURES / name).read_text()

    return _load

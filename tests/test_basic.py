# tests/test_basic.py
from app.tools import search_flights
def test_flights():
    data = search_flights("BLR","GOI","2025-12-20")
    assert len(data) > 0

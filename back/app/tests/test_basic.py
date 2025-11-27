import pytest

def test_sample_assertion():
    """Basic sample test to get started."""
    assert 1 == 1, "Basic assertion should always pass"

def test_another_sample():
    """Another sample test."""
    sample_list = [1, 2, 3]
    assert len(sample_list) == 3, "List length should be 3"
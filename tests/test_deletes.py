import pytest
from supertree import SuperTree


def test_delete_leaf():
    d = SuperTree()
    d.A.B = 1
    del d.A.B

    assert d.A.to_plain() == {}  # A exists as dict node now (created), but empty


def test_delete_top_level_branch():
    d = SuperTree()
    d.A.B = 1
    del d.A

    assert d.to_plain() == {}


def test_delete_missing_raises():
    d = SuperTree()
    with pytest.raises(KeyError):
        del d.A  # A doesn't exist

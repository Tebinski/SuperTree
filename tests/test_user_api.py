import pytest
from supertree import SuperTree


def test_dot_create_and_read_leaf():
    d = SuperTree()
    d.Bocata.Lechuga = 3
    assert d.Bocata.Lechuga.value() == 3


def test_dot_print_subtree_is_dict_like():
    d = SuperTree()
    d.A.B.C = 3
    d.A.B.D = 4
    assert d.A.B.to_plain() == {"C": 3, "D": 4}


def test_keep_value_node_with_children():
    d = SuperTree()
    d.A.B = 2
    d.A.set_value(10)  # A has node value + child B

    assert d.A.value() == 10
    assert d.A.children() == {"B": 2}
    assert d.A.to_plain() == {"__value__": 10, "B": 2}


def test_leaf_then_child_keeps_value():
    d = SuperTree()
    d.A = 3
    d.A.B = 4   # should keep A's value, not lose it

    assert d.A.value() == 3
    assert d.A.children() == {"B": 4}
    assert d.A.to_plain() == {"__value__": 3, "B": 4}


def test_k_allows_invalid_identifier_keys():
    d = SuperTree()
    d.k("Hamburguesa doble").k("Carne 80/20").set_value(12)

    assert d.k("Hamburguesa doble").k("Carne 80/20").value() == 12
    assert d.to_plain()["Hamburguesa doble"]["Carne 80/20"]["__value__"] == 12

from supertree import SuperTree


def test_proxy_reflects_later_mutations():
    d = SuperTree()
    d.A.B = 1

    a = d.A  # guardo proxy antes de mutar

    # Mutación posterior (sin depender de internals)
    d.A.B = 999

    assert a.B.value() == 999


def test_proxy_reflects_replacement_of_subtree_via_plain_assignment():
    d = SuperTree()
    d.A.B = 1
    a = d.A

    # Reemplazo del subárbol A por un nodo con valor y nuevos hijos
    d.A.set_value(5)
    d.A.C = 7

    assert a.value() == 5
    assert a.children()["C"] == 7

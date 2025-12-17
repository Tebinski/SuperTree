from supertree import SuperTree


def test_to_plain_is_json_safe_structure():
    d = SuperTree()
    d.A.B = 1
    d.A.set_value(9)

    plain = d.to_plain()
    assert isinstance(plain, dict)
    assert plain == {"A": {"__value__": 9, "B": 1}}


def test_eq_uses_plain_semantics():
    d1 = SuperTree()
    d2 = SuperTree()

    d1.A.B = 1
    d1.A.set_value(9)

    d2.A.B = 1
    d2.A.set_value(9)

    assert d1 == d2

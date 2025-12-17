from supertree import SuperTree


def test_find_with_wildcard_matches_multiple_paths():
    d = SuperTree()
    d.Shop.Fruits.Orange = 1
    d.Shop.Groceries.Orange = 2
    d.Shop.Groceries.Apple = 3

    matches = d.find("Shop*Orange")

    assert {m.path for m in matches} == {
        ("Shop", "Fruits", "Orange"),
        ("Shop", "Groceries", "Orange"),
    }
    assert {m.path_str() for m in matches} == {
        "Shop.Fruits.Orange",
        "Shop.Groceries.Orange",
    }
    assert {m.value() for m in matches} == {1, 2}

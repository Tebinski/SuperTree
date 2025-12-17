from supertree import SuperTree


def test_iter_leaves_includes_node_values_and_leaf_values():
    d = SuperTree()
    d.A.B = 1
    d.A.set_value(9)

    leaves = dict(d.iter_leaves())
    # A's own value is a "leaf" at path ("A",)
    assert leaves[("A",)] == 9
    assert leaves[("A", "B")] == 1


def test_to_flat_dict_joins_paths():
    d = SuperTree()
    d.A.B = 1
    d.A.set_value(9)

    flat = d.to_flat_dict()
    assert flat["A"] == 9
    assert flat["A.B"] == 1

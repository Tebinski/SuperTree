README.md

# SuperTree (dot-access tree dictionary)

SuperTree is a small Python utility that treats nested dictionaries like a tree and lets you **create, read, update, and delete** nested values using **dot notation**:

```py
d.Bocata.Lechuga = 3
d.Bocata.Tomate = 40
print(d.Bocata)  # {'Lechuga': 3, 'Tomate': 40}
```

Unlike most dot-access dict wrappers, SuperTree supports nodes that have both:

a value (e.g. a subtotal / aggregate)

children (nested keys)

This is useful for data where intermediate nodes store summaries of their descendants.

Features

Dot access for valid identifiers: d.A.B.C = 3

Arbitrary keys via .k("any key") (spaces, hyphens, etc.)

Node can store a value and children (value stored internally via a sentinel)

Delete branches/leaves with del

Export to a fully serializable structure with to_plain()

Compare trees using logical equality (__eq__ based on to_plain())

Iterate leaves and flatten paths:

iter_leaves() → yields (path_tuple, value)

to_flat_dict() → {"A.B.C": 3, ...}

Search by path with glob patterns using find():

find("Bocata*Tomate") → list of PathProxy for matching paths

Installation

No dependencies. Just copy supertree.py into your project (or package it later).

Quick start
d = SuperTree()

# Create leaves
d.Bocata.Lechuga = 3
d.Bocata.Tomate = 40
d.Hamburguesa.Ternera = 12

print(d.Bocata)          # {'Lechuga': 3, 'Tomate': 40}
print(d.Bocata.Tomate)   # 40

Node value + children (keep both)
d.Bocata.set_value(43)   # Bocata has its own value AND children

print(d.Bocata)
# {'__value__': 43, 'Lechuga': 3, 'Tomate': 40}

print(d.Bocata.value())  # 43
print(d.Bocata.children())  # {'Lechuga': 3, 'Tomate': 40}

Arbitrary keys
d.k("Hamburguesa doble").k("Carne 80/20").set_value(99)
print(d.to_plain())

Delete
del d.Bocata.Tomate
del d.Hamburguesa

Serialization

Use to_plain() to obtain a JSON-safe structure:

plain = d.to_plain()
# dict of dicts with "__value__" for node values

Flatten / leaves
for path, value in d.iter_leaves():
    print(path, value)

flat = d.to_flat_dict()
# {"Bocata": 43, "Bocata.Lechuga": 3, "Bocata.Tomate": 40, ...}

Notes / design choices

Dot access is only enabled for keys that are valid Python identifiers (and not keywords).

For everything else, use .k("...").

Internal storage uses a unique sentinel key for node values to avoid collisions with real keys.

to_plain() converts the sentinel into "__value__" for readability and serialization.

## Examples

Below is a set of user-facing examples (all in English) you can drop into your README under an “Examples” section. They assume your public API is:

- SuperTree()
- dot access via d.A.B.C
- arbitrary keys via d.k("...")
- node value support via .set_value(...) and .value()
- .children(), .to_plain(), .iter_leaves(), .to_flat_dict()
- deletion via del


```py

from supertree import SuperTree

d = SuperTree()

d.Bocata.Lechuga = 3
d.Bocata.Tomate = 40
d.Hamburguesa.Ternera = 12

print(d.to_plain())
# {
#   "Bocata": {"Lechuga": 3, "Tomate": 40},
#   "Hamburguesa": {"Ternera": 12}
# }
```

2) Read values
print(d.Bocata.Tomate.value())
# 40

print(d.Bocata.to_plain())
# {"Lechuga": 3, "Tomate": 40}

3) Update (overwrite) a leaf value
d.Bocata.Tomate = 99
print(d.Bocata.Tomate.value())
# 99

4) Nodes can have a value and children

This is useful when a parent stores a subtotal / summary of its descendants.

d.Bocata.set_value(142)  # parent node value
d.Bocata.Lechuga = 3
d.Bocata.Tomate = 99

print(d.Bocata.to_plain())
# {"__value__": 142, "Lechuga": 3, "Tomate": 99}

print(d.Bocata.value())
# 142

print(d.Bocata.children())
# {"Lechuga": 3, "Tomate": 99}

5) “Leaf then child” keeps the original value (no data loss)
d.A = 3
d.A.B = 4

print(d.A.to_plain())
# {"__value__": 3, "B": 4}

6) Use .k("...") for keys that are not valid Python identifiers

Dot notation only works for keys like Bocata, Tomate, WingArea (valid identifiers).
For keys with spaces, hyphens, punctuation, leading digits, etc., use .k().

d.k("Hamburguesa doble").k("Carne 80/20").set_value(12)

print(d.k("Hamburguesa doble").k("Carne 80/20").value())
# 12

print(d.to_plain()["Hamburguesa doble"]["Carne 80/20"]["__value__"])
# 12

7) Deleting leaves and branches
d.Bocata.Lechuga = 3
d.Bocata.Tomate = 40

del d.Bocata.Tomate
print(d.Bocata.to_plain())
# {"Lechuga": 3}   (and possibly "__value__" if you set it)

del d.Bocata
print(d.to_plain())
# {}

8) Export a JSON-safe structure with to_plain()

to_plain() returns a structure you can safely serialize to JSON.

import json

plain = d.to_plain()
json_text = json.dumps(plain, indent=2, sort_keys=True)
print(json_text)

9) Iterate over leaves (paths + values)

iter_leaves() yields (path_tuple, value) for every leaf.
If a node has its own value, that value is considered a “leaf” at that node’s path.

d = SuperTree()
d.A.set_value(9)
d.A.B = 1

for path, value in d.iter_leaves():
    print(path, value)

# ('A',) 9
# ('A', 'B') 1

10) Flatten to a dict of “dotted paths”
d = SuperTree()
d.A.set_value(9)
d.A.B = 1

flat = d.to_flat_dict()
print(flat)
# {"A": 9, "A.B": 1}

11) Equality compares logical content (not internal storage)

Two trees are equal if their to_plain() outputs are equal.

d1 = SuperTree()
d2 = SuperTree()

d1.A.set_value(9); d1.A.B = 1
d2.A.set_value(9); d2.A.B = 1

assert d1 == d2

12) “No stale proxies” (no caching)

You can keep a reference to a subtree proxy and it will reflect later changes.

d = SuperTree()
d.A.B = 1

a = d.A       # store a subtree proxy
d.A.B = 999   # mutate later

print(a.B.value())
# 999
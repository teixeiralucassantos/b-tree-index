# b-tree-index

A balanced B-tree ordered index built from scratch (CLRS-style,
parameterized by minimum degree `t`): every node holds between
`t - 1` and `2t - 1` keys, keeping the tree's height logarithmic and
every leaf at exactly the same depth - the design most relational
database indexes are actually built on, since a wide node reads
about as cheaply as a narrow one from disk.

## Decisions worth knowing

- **A full node is split on the way *down* during insertion, before
  descending into it** - not only when a leaf later overflows. This
  is what guarantees the parent always has room to absorb the
  split's promoted median key without itself needing a second,
  separate pass: by the time a node is about to receive a new key,
  it is already guaranteed to have space.
- **A full root is split first, growing the tree upward by exactly
  one level**, rather than trying to split a root that has no
  parent to promote a key into. This is the only way a B-tree's
  height increases - always at the root, never partway down.
- **Inserting an already-present key updates its value in place
  rather than inserting a duplicate.** A B-tree index here behaves
  like a dict mapping each key to one value, not a multimap - tested
  explicitly to confirm repeated insertion of existing keys never
  grows the tree.

## Usage

```python
from b_tree_index import BTree

index = BTree(min_degree=4)
index.insert(42, "customer-42")
index.search(42)        # "customer-42"
index.in_order()        # every (key, value) pair in ascending key order
index.height()          # tree height, logarithmic in the number of keys
```

## Tests

`pytest` (12 tests) plus an end-to-end demo: indexing 10,000
simulated customer records by numeric ID, confirming the tree height
stays small even at that scale, updating an existing record without
growing the index, and a range-style query over the ordered
traversal.

- `test_inserting_enough_keys_to_force_a_split_keeps_every_key_findable`
  is the direct regression coverage for the split-redistribution
  logic - the single place a hand-written B-tree is most likely to
  have a subtle bug (losing a key, a value, or a child pointer
  during the split).
- The demo's height check at 10,000 keys is a larger-scale version
  of the same concern: if splitting were ever broken in a way that
  degraded the tree into something closer to a linked list, the
  height would be far larger than the few levels actually observed.

## Known limitations

- No delete operation: B-tree deletion needs its own separate set of
  rebalancing cases (borrowing from a sibling, merging nodes) that
  are meaningfully more involved than insertion's split-on-the-way-
  down approach - this is deliberately out of scope here rather than
  implemented half-correctly, the same choice made for the
  red-black-tree-map project in this collection.
- Keys must support `<`, `>`, and `==` comparisons consistently (as
  with any ordered structure); there is no custom comparator
  parameter.

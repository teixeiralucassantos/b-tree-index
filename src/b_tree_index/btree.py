"""A balanced B-tree ordered index built from scratch (CLRS-style,
minimum degree `t`): every node holds between `t - 1` and `2t - 1`
keys (except the root, which may hold fewer), keeping the tree's
height logarithmic and every leaf at exactly the same depth. Unlike
a binary search tree, a B-tree node branches many ways at once -
the design that makes it suitable as a disk-backed index, where
reading one wide node costs about the same as reading a narrow
one."""

from __future__ import annotations

__all__ = ["BTree"]


class _Node:
    __slots__ = ("keys", "values", "children", "is_leaf")

    def __init__(self, is_leaf: bool) -> None:
        self.keys: list = []
        self.values: list = []
        self.children: list["_Node"] = []
        self.is_leaf = is_leaf


class BTree:
    def __init__(self, min_degree: int = 3) -> None:
        if min_degree < 2:
            raise ValueError("min_degree must be at least 2")
        self.min_degree = min_degree
        self._root = _Node(is_leaf=True)
        self._size = 0

    def __len__(self) -> int:
        return self._size

    def search(self, key):
        node = self._root
        while True:
            i = 0
            while i < len(node.keys) and key > node.keys[i]:
                i += 1
            if i < len(node.keys) and key == node.keys[i]:
                return node.values[i]
            if node.is_leaf:
                raise KeyError(key)
            node = node.children[i]

    def __contains__(self, key) -> bool:
        try:
            self.search(key)
            return True
        except KeyError:
            return False

    def _split_child(self, parent: _Node, index: int) -> None:
        """Splits `parent.children[index]`, a full (2t - 1 key)
        node, into two (t - 1 key) nodes, promoting its median key
        up into `parent`. Called BEFORE descending into a full
        node during insertion - splitting on the way down, rather
        than only when a leaf overflows, is what guarantees the
        parent always has room to absorb the median without itself
        needing a second pass."""
        t = self.min_degree
        full_child = parent.children[index]
        new_right = _Node(is_leaf=full_child.is_leaf)

        median_key = full_child.keys[t - 1]
        median_value = full_child.values[t - 1]

        new_right.keys = full_child.keys[t:]
        new_right.values = full_child.values[t:]
        full_child.keys = full_child.keys[: t - 1]
        full_child.values = full_child.values[: t - 1]

        if not full_child.is_leaf:
            new_right.children = full_child.children[t:]
            full_child.children = full_child.children[:t]

        parent.children.insert(index + 1, new_right)
        parent.keys.insert(index, median_key)
        parent.values.insert(index, median_value)

    def insert(self, key, value) -> None:
        root = self._root
        if len(root.keys) == 2 * self.min_degree - 1:
            # The root is full: split it first so the tree grows
            # upward by exactly one level, rather than trying (and
            # failing) to cram a split into a root with no parent to
            # promote a median key into.
            new_root = _Node(is_leaf=False)
            new_root.children.append(root)
            self._root = new_root
            self._split_child(new_root, 0)
            self._insert_into_non_full(new_root, key, value)
        else:
            self._insert_into_non_full(root, key, value)

    def _insert_into_non_full(self, node: _Node, key, value) -> None:
        i = len(node.keys) - 1

        if node.is_leaf:
            # Find the insertion point by shifting larger keys
            # rightward, or update in place if the key already
            # exists - a B-tree index maps each key to a single
            # value, like a dict, not a multimap.
            while i >= 0 and key < node.keys[i]:
                i -= 1
            if i >= 0 and node.keys[i] == key:
                node.values[i] = value
                return
            node.keys.insert(i + 1, key)
            node.values.insert(i + 1, value)
            self._size += 1
            return

        while i >= 0 and key < node.keys[i]:
            i -= 1
        if i >= 0 and node.keys[i] == key:
            node.values[i] = value
            return
        i += 1

        if len(node.children[i].keys) == 2 * self.min_degree - 1:
            self._split_child(node, i)
            if key > node.keys[i]:
                i += 1
            elif key == node.keys[i]:
                node.values[i] = value
                return

        self._insert_into_non_full(node.children[i], key, value)

    def in_order(self) -> list[tuple]:
        """Every `(key, value)` pair in ascending key order - a
        B-tree's in-order traversal interleaves each node's own
        keys between recursive visits to its children, unlike a
        binary tree's strictly left-then-self-then-right pattern,
        since a node here can have many children and many keys at
        once."""
        result: list[tuple] = []
        self._in_order_from(self._root, result)
        return result

    def _in_order_from(self, node: _Node, result: list) -> None:
        if node.is_leaf:
            result.extend(zip(node.keys, node.values))
            return
        for i, key in enumerate(node.keys):
            self._in_order_from(node.children[i], result)
            result.append((key, node.values[i]))
        self._in_order_from(node.children[-1], result)

    def height(self) -> int:
        height = 0
        node = self._root
        while not node.is_leaf:
            height += 1
            node = node.children[0]
        return height

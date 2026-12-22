import random

import pytest

from b_tree_index import BTree


class TestConstruction:
    def test_min_degree_below_two_raises(self):
        with pytest.raises(ValueError):
            BTree(min_degree=1)

    def test_an_empty_tree_has_length_zero(self):
        assert len(BTree()) == 0


class TestSearch:
    def test_searching_an_empty_tree_raises(self):
        with pytest.raises(KeyError):
            BTree().search(5)

    def test_insert_then_search(self):
        bt = BTree(min_degree=2)
        bt.insert(5, "five")
        assert bt.search(5) == "five"

    def test_contains(self):
        bt = BTree(min_degree=2)
        bt.insert(5, "five")
        assert 5 in bt
        assert 6 not in bt

    def test_inserting_an_existing_key_updates_its_value_without_growing(self):
        bt = BTree(min_degree=2)
        bt.insert(5, "old")
        bt.insert(5, "new")
        assert bt.search(5) == "new"
        assert len(bt) == 1


class TestOrderedTraversal:
    def test_in_order_returns_keys_in_sorted_order_regardless_of_insertion_order(self):
        bt = BTree(min_degree=2)
        for k in [10, 5, 15, 3, 7, 12, 20, 1]:
            bt.insert(k, k * 10)
        keys = [k for k, v in bt.in_order()]
        assert keys == sorted([10, 5, 15, 3, 7, 12, 20, 1])

    def test_values_are_correctly_paired_with_their_keys(self):
        bt = BTree(min_degree=2)
        for k in [10, 5, 15, 3, 7]:
            bt.insert(k, f"value-{k}")
        for key, value in bt.in_order():
            assert value == f"value-{key}"


class TestSplittingBehavior:
    def test_inserting_enough_keys_to_force_a_split_keeps_every_key_findable(self):
        """With min_degree=2, a node holds at most 3 keys before
        splitting - 10 insertions guarantees at least one split,
        and every previously inserted key must still be findable
        afterward if the split correctly redistributed keys and
        children."""
        bt = BTree(min_degree=2)
        keys = list(range(10))
        for k in keys:
            bt.insert(k, k * 100)
        assert all(bt.search(k) == k * 100 for k in keys)
        assert len(bt) == 10

    def test_the_tree_height_grows_as_more_keys_are_inserted(self):
        bt = BTree(min_degree=2)
        assert bt.height() == 0
        for k in range(50):
            bt.insert(k, k)
        assert bt.height() > 0


class TestStressRoundTrip:
    def test_a_large_random_insertion_sequence_stays_fully_sorted_and_searchable(self):
        rng_order = random.Random(7)
        bt = BTree(min_degree=3)
        keys = list(range(500))
        rng_order.shuffle(keys)

        for k in keys:
            bt.insert(k, k * 2)

        assert len(bt) == 500
        assert [k for k, v in bt.in_order()] == sorted(keys)
        assert all(bt.search(k) == k * 2 for k in keys)

    def test_updating_existing_keys_during_a_large_insertion_sequence_never_grows_the_tree(self):
        rng = random.Random(3)
        bt = BTree(min_degree=3)
        for k in range(200):
            bt.insert(k, "first")
        for k in range(200):
            bt.insert(k, "second")  # every key already exists - pure updates
        assert len(bt) == 200
        assert all(bt.search(k) == "second" for k in range(200))

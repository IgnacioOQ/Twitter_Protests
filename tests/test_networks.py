import unittest

import numpy as np
import pandas as pd

from src.common.networks import giant_component, retweet_network

# (author, retweeter) rows. Authors: a, b, c, d, e. x retweets but never authors.
ROWS = [
    ("a", "b"), ("a", "b"), ("b", "a"),   # a <-> b, a->b weight 2
    ("b", "c"), ("c", "a"),               # closes the cycle a -> b -> c -> a
    ("d", "a"),                           # d -> a: d joins weakly, not strongly
    ("a", "x"),                           # x is not an author: dropped
    ("e", "e"),                           # self-retweet: dropped
]


def chunks(size=3):
    frame = pd.DataFrame(ROWS, columns=["TW_Author_ID", "RT_Author_ID"])
    return lambda: (frame.iloc[i:i + size] for i in range(0, len(frame), size))


class RetweetNetworkTest(unittest.TestCase):
    def setUp(self):
        self.net = retweet_network(chunks(), "TW_Author_ID", "RT_Author_ID")

    def edges(self, net):
        frame = net.edges_frame()
        return {(r.author_id, r.retweeter_id): r.weight for r in frame.itertuples()}

    def test_edges_follow_the_legacy_rules(self):
        self.assertEqual(self.edges(self.net), {("a", "b"): 2, ("b", "a"): 1, ("b", "c"): 1,
                                                ("c", "a"): 1, ("d", "a"): 1})

    def test_nodes_are_authors_with_edges(self):
        self.assertEqual(list(self.net.ids), ["a", "b", "c", "d", "e"])
        self.assertEqual(self.net.n_nodes, 4)  # e has only a self-retweet

    def test_chunking_does_not_change_the_result(self):
        other = retweet_network(chunks(size=1), "TW_Author_ID", "RT_Author_ID")
        self.assertEqual(self.edges(other), self.edges(self.net))

    def test_strong_and_weak_giant_components(self):
        strong = giant_component(self.net, "strong")
        weak = giant_component(self.net, "weak")
        self.assertEqual((strong.n_nodes, len(strong.src)), (3, 4))
        self.assertEqual((weak.n_nodes, len(weak.src)), (4, 5))
        self.assertNotIn(("d", "a"), self.edges(strong))

    def test_weights_are_integers_and_codes_do_not_overflow(self):
        self.assertEqual(self.net.weight.dtype, np.int64)
        self.assertEqual(int(self.net.weight.sum()), 6)


if __name__ == "__main__":
    unittest.main()

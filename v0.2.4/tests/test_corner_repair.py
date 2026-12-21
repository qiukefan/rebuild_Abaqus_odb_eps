from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from fit_projection import repair_corner


class CornerRepairTests(unittest.TestCase):
    def setUp(self):
        self.node = 83017
        self.xy = {self.node: (0., 0.)}
        self.short = dict(edgeLabels=[42, self.node, 250], half=1,
                          vertices=[[0., 0.], [0., .04]], maxResidualPt=.0001)
        self.bad = dict(edgeLabels=[self.node, 93, 619], half=0,
                        vertices=[[0., .04], [3., 0.]], maxResidualPt=.04)

    def match(self, points, unique):
        self.assertTrue(unique)
        self.assertEqual(sorted(points.tolist()), [[0., 0.], [3., 0.]])
        return dict(self.bad, vertices=points.tolist(), maxResidualPt=.0002)

    def test_arbitrary_labels_and_half_orientation(self):
        parts = [self.short, self.bad]
        log = repair_corner(parts, self.xy, self.match)
        self.assertEqual(log["nodeLabel"], self.node)
        self.assertEqual(parts[1]["maxResidualPt"], .0002)

    def test_reverse(self):
        for seg in (self.short, self.bad):
            seg["vertices"].reverse()
        log = repair_corner([self.bad, self.short], self.xy, self.match)
        self.assertEqual(log["segmentIndex"], 0)

    def test_other_half_of_same_edge_is_not_incident(self):
        self.short["half"] = 0
        self.assertIsNone(repair_corner([self.short, self.bad], self.xy, self.match))

    def test_ambiguous_projection(self):
        self.assertIsNone(repair_corner([self.short, self.bad], self.xy, lambda *a, **k: None))

    def test_unrelated_short_segment(self):
        self.short["vertices"][1] = [0., .02]
        self.assertIsNone(repair_corner([self.short, self.bad], self.xy, self.match))

    def test_large_detour(self):
        self.bad["vertices"][0] = self.short["vertices"][1] = [0., .09]
        self.assertIsNone(repair_corner([self.short, self.bad], self.xy, self.match))

    def test_two_bad_segments(self):
        self.assertIsNone(repair_corner([self.short, self.bad, self.bad], self.xy, self.match))

    def test_wrong_edge_after_correction(self):
        def other(points, unique):
            return dict(self.match(points, unique), edgeLabels=[self.node, 93, 888])
        self.assertIsNone(repair_corner([self.short, self.bad], self.xy, other))

    def test_correction_still_out_of_tolerance(self):
        self.assertIsNone(repair_corner([self.short, self.bad], self.xy,
                                        lambda *args, **kwargs: self.bad))

    def test_anchor_far_from_common_node(self):
        self.xy[self.node] = (.01, 0.)
        self.assertIsNone(repair_corner([self.short, self.bad], self.xy, self.match))

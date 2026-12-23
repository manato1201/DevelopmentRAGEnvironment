"""HoudiniReference のノード解説（data/nodes.json）を、Reference タブの項目に結び付けるテスト（2026-12-23）。
通信は、偽物に差し替える（実際には呼ばない）。

実行（リポジトリのルートで）:  uv run --with PySide6 python -m unittest houdini/tests/test_reference_site_nodes.py -v
"""

from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python_panels"))

import reference_author as ra  # noqa: E402
import reference_data as rd  # noqa: E402

NODES = [
    {"id": "scatter", "name": "Scatter", "type": "scatter::2.0", "context": "SOP", "cautions": ["点の数は固定 <b>"],
     "combos": [{"title": "面に撒く", "chain": ["Grid", "Scatter", "Copy to Points"], "note": "x"}],
     "before_after": {"image": {"before": "a.svg"}}},
    {"id": "block", "name": "Block Begin / End", "type": "block_begin / block_end", "context": "SOP"},
    {"id": "camera", "name": "Camera", "type": "cam", "context": "OBJ"},
    {"id": "skelblend", "name": "Skeleton Blend", "type": "kinefx::skeletonblend::3.0", "context": "SOP"},
    {"id": "opengl", "name": "OpenGL ROP", "type": "opengl", "context": "ROP"},
]


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def item(key: str, kind: str = "node") -> dict:
    return {"kind": kind, "key": key, "name": key.split("/")[-1], "label": "x", "context": key.split("/")[0]}


class MatchReferenceNodeTest(unittest.TestCase):
    def test_matches_by_context_and_type_ignoring_the_version(self) -> None:
        for key, expected in (("sop/scatter", "scatter"), ("sop/block_begin", "block"), ("sop/block_end", "block"), ("obj/cam", "camera"),
                              ("sop/kinefx--skeletonblend", "skelblend"), ("sop/kinefx--skeletonblend-3.0", "skelblend"),
                              ("out/opengl", "opengl")):
            with self.subTest(key=key):
                found = rd.match_reference_node(NODES, item(key))
                self.assertEqual((found or {}).get("id"), expected)

    def test_other_contexts_and_kinds_do_not_match(self) -> None:
        self.assertIsNone(rd.match_reference_node(NODES, item("dop/scatter")))
        self.assertIsNone(rd.match_reference_node(NODES, item("sop/skeletonblend")))  # 名前空間つきは、別のノード
        self.assertIsNone(rd.match_reference_node(NODES, item("sop/scatter", kind="apex")))
        self.assertIsNone(rd.match_reference_node([], item("sop/scatter")))


class NodePageHtmlTest(unittest.TestCase):
    def test_the_page_link_cautions_and_combos_are_shown_escaped(self) -> None:
        html = rd.entry_html(item("sop/scatter"), {"what": "点を散らす"}, [], node_page=NODES[0])
        self.assertIn("https://houdini-reference.vercel.app/#nodes/scatter", html)
        self.assertIn("点の数は固定 &lt;b&gt;", html)
        self.assertIn("Grid → Scatter → Copy to Points", html)
        self.assertIn("図", html)

    def test_nothing_is_added_without_a_page(self) -> None:
        html = rd.entry_html(item("sop/scatter"), {"what": "点を散らす"}, [])
        self.assertNotIn("houdini-reference.vercel.app", html)


class FetchReferenceNodesTest(unittest.TestCase):
    def test_nodes_are_fetched_from_their_own_url_and_cached_for_a_day(self) -> None:
        calls = []

        def opener(url):
            calls.append(url)
            return FakeResponse(json.dumps({"nodes": NODES}).encode("utf-8"))

        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(len(ra.fetch_reference_nodes(d, now=1000.0, opener=opener)), len(NODES))
            self.assertEqual(len(ra.fetch_reference_nodes(d, now=2000.0, opener=opener)), len(NODES))
            self.assertEqual(calls, [rd.HOUDINI_REFERENCE_NODES_URL])
            self.assertEqual(len(ra.cached_reference_list(d, ra.REFERENCE_NODES_CACHE_NAME, "nodes")), len(NODES))
            self.assertEqual(ra.cached_reference_list(d, ra.REFERENCE_CACHE_NAME, "items"), [])


if __name__ == "__main__":
    unittest.main()

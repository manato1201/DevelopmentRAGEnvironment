"""形の変化が分かりやすい例は、撮影の入力に Houdini の testGeometry（豚の頭・ゴムのおもちゃ）を使う（2026-12-24）。

実行（リポジトリのルートで）:  uv run python -m unittest houdini/tests/test_reference_testgeo.py -v
"""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "houdini" / "python_panels"))
sys.path.insert(0, str(ROOT / "scripts" / "reference_capture"))

import recipes_testgeo as tg  # noqa: E402
from recipes import RECIPES  # noqa: E402

BY_KEY = {r["key"]: r for r in RECIPES}


def _types(recipe: dict) -> list[str]:
    specs = recipe.get("inputs") or ([recipe["input"]] if recipe.get("input") else [])
    specs = specs + list((recipe.get("graph") or {}).get("nodes") or [])
    return [t if isinstance(t, str) else t[0] for t in (s.get("type") for s in specs)]


class TestGeometryRecipeTest(unittest.TestCase):
    def test_every_override_points_at_a_real_recipe_and_uses_test_geometry(self) -> None:
        self.assertGreaterEqual(len(tg.OVERRIDES), 20)
        for key in tg.OVERRIDES:
            self.assertIn(key, BY_KEY, key)
            self.assertTrue(any(t.startswith("testgeometry_") for t in _types(BY_KEY[key])), key)

    def test_shelf_tools_follow_their_node_recipe(self) -> None:
        for key in ("shelf/sop_scatter_2_0", "shelf/sop_polyreduce_2_0", "shelf/dynamics_vellumcloth"):
            self.assertTrue(any(t.startswith("testgeometry_") for t in _types(BY_KEY[key])), key)

    def test_vex_texts_no_longer_call_the_input_a_sphere(self) -> None:
        for key, recipe in BY_KEY.items():
            if key in tg.OVERRIDES and key.startswith("vex/"):
                self.assertNotIn("球", recipe["see"], key)

    def test_cloth_still_collides_with_a_node_named_ball(self) -> None:
        graph = BY_KEY["sop/vellumsolver"]["graph"]
        names = [n["name"] for n in graph["nodes"]]
        self.assertIn("ball", names)
        for node in graph["nodes"]:
            for source in node.get("inputs") or []:
                source = source if isinstance(source, str) else source[0]
                self.assertIn(source, names[:names.index(node["name"])], node["name"])  # 入力は、先に作る

    def test_vex_example_text_names_the_test_geometry(self) -> None:
        sys.path.insert(0, str(ROOT / "scripts"))
        import align_reference_examples as align

        self.assertIn("豚の頭", align.describe({"type": "testgeometry_pighead"}))
        text = align.example_text(BY_KEY["vex/ntransform"])
        self.assertIn("豚の頭", text)
        self.assertIn("法線", text)
        self.assertNotIn("testgeometry", text)

    def test_vex_texts_are_made_from_the_recipes_that_were_shot(self) -> None:
        import align_reference_examples as align

        texts = {key: example for key, example, _point in align.texts()}
        self.assertIn("豚の頭", texts["vex/scale"])

    def test_notes_do_not_describe_the_old_inputs(self) -> None:
        for key in tg.OVERRIDES:
            note = BY_KEY[key].get("note") or ""
            self.assertNotIn("grid の", note, key)
            self.assertNotIn("球の SDF", note, key)


if __name__ == "__main__":
    unittest.main()

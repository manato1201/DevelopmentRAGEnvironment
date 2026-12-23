"""Reference の詳細の、ノード画面のすぐ下に出す「コード全文」のテスト（2026-12-24）。

実行（リポジトリのルートで）:  uv run --with PySide6 python -m unittest houdini/tests/test_reference_code.py -v
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python_panels"))

import reference_data as rd  # noqa: E402

MAIN = "float h = sin(@P.x);\nif (h < 0) {\n    h = 0;\n}\n@P.y = h;"
PREP = "f@height = 1.0;"
CONDITIONS = {
    "frame": 1, "display": "node",
    "nodes": [
        {"name": "in0", "type": "grid", "label": "Grid", "parms": [], "inputs": []},
        {"name": "in0_0", "type": "attribwrangle", "label": "Attribute Wrangle",
         "parms": [{"name": "snippet", "label": "VEXpression", "value": PREP}], "inputs": [{"index": 0, "from": "in0"}]},
        {"name": "node", "type": "attribwrangle", "label": "Attribute Wrangle",
         "parms": [{"name": "snippet", "label": "VEXpression", "value": MAIN}], "inputs": [{"index": 0, "from": "in0_0"}]},
        {"name": "unused", "type": "attribwrangle", "label": "Attribute Wrangle",
         "parms": [{"name": "snippet", "label": "VEXpression", "value": "v@Cd = 0;"}], "inputs": [{"index": 0, "from": "in0"}]},
    ],
}
ITEM = {"kind": "vex", "key": "vex/sin", "label": "sin"}


class CodeBlocksTest(unittest.TestCase):
    def test_takes_the_shot_node_first_then_the_input_setup_and_skips_unconnected_nodes(self) -> None:
        blocks = rd.code_blocks({"what": "x", "conditions": CONDITIONS})
        self.assertEqual([code for _title, code in blocks], [MAIN, PREP])
        self.assertIn("入力", blocks[1][0])

    def test_entry_code_is_used_when_there_is_no_shot_network(self) -> None:
        code = "a = 2.0\nb = a * 3.0\nBindOutput(b)"
        self.assertEqual([c for _t, c in rd.code_blocks({"what": "x", "code": code})], [code])

    def test_no_code_no_blocks(self) -> None:
        self.assertEqual(rd.code_blocks({"what": "x"}), [])
        self.assertEqual(rd.code_blocks(None), [])


class CodeHtmlTest(unittest.TestCase):
    def test_full_code_sits_between_the_pictures_and_the_explanation(self) -> None:
        html = rd.entry_html(ITEM, {"what": "波を作る", "conditions": CONDITIONS}, media="<img src='PICTURES'>")
        picture, code, text = html.index("PICTURES"), html.index("コード全文"), html.index("何をする")
        self.assertLess(picture, code)
        self.assertLess(code, text)
        block = html[code:text]
        self.assertIn("if (h &lt; 0) {\n    h = 0;\n}", block)  # 改行と字下げを保ち、エスケープする
        self.assertIn("pre-wrap", block)  # 狭いパネルでは、折り返す

    def test_no_code_section_without_code(self) -> None:
        self.assertNotIn("コード全文", rd.entry_html(ITEM, {"what": "x"}))

    def test_apex_code_is_labelled_apex_script(self) -> None:
        html = rd.entry_html({"kind": "apex", "key": "apex/Add", "label": "Add"}, {"what": "足す", "code": "BindOutput(x)"})
        self.assertIn("APEX Script", html)


class CodeStorageTest(unittest.TestCase):
    CODE = "# 資料ではなく、コメント\nif True:\n    x = 1\nBindOutput(x)"

    def test_save_and_load_keep_newlines_and_indentation(self) -> None:
        with tempfile.TemporaryDirectory() as base:
            self.assertTrue(rd.save_entry(base, "apex", "apex/Add", {"what": "足す", "code": self.CODE}))
            self.assertEqual(rd.load_entry(base, "apex", "apex/Add")["code"], self.CODE)

    def test_sanitize_keeps_the_code_as_is(self) -> None:
        self.assertEqual(rd.sanitize_entry({"what": "足す", "code": self.CODE})["code"], self.CODE)

    def test_sanitize_drops_non_text_code(self) -> None:
        self.assertNotIn("code", rd.sanitize_entry({"what": "x", "code": ["a"]}))


if __name__ == "__main__":
    unittest.main()

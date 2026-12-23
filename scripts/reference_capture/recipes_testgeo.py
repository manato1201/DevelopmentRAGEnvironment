"""形の変化が分かりやすい例は、撮影の入力を、Houdini の testGeometry（豚の頭・ゴムのおもちゃ）に差し替える（2026-12-24）。
recipes.py の最後で apply() を呼ぶ。板のまま見た方が分かるもの（高さの変化・押し出し・波など）は、差し替えない。

大きさの目安（実機で測った値）: testgeometry_pighead は約 2 × 1.9 × 2.2。testgeometry_rubbertoy は約 2 × 1.65 × 1.8 で、高さは y = -0.27 〜 1.39。
"""

from __future__ import annotations

import copy

PIG = {"type": "testgeometry_pighead"}
PIG_N = {"type": "testgeometry_pighead", "after": [{"type": "normal"}]}  # 法線 N を使う例のため
TOY = {"type": "testgeometry_rubbertoy"}
TOY_BOTTOM, TOY_HEIGHT = -0.27, 1.66
PIG_TEXT = "豚の頭（Test Geometry: Pig Head）"

_BEND = {"origin": [0, TOY_BOTTOM, 0], "dir": [0, 1, 0], "length": TOY_HEIGHT}
_SMOOTH = {"input": {**TOY, "after": [{"type": "pointjitter", "parms": {"scale": 0.04}}]},
           "note": "入力は、ゴムのおもちゃ（Test Geometry: Rubber Toy）の点を Point Jitter でずらした、ざらざらの形。strength は、パラメータ画面で「Strength」と表示される値"}
_SCATTER = {"input": PIG, "parms": {"npts": 1500}, "sweep": {"parm": "npts", "from": 50, "to": 1500}}
_POLYREDUCE = {"input": PIG}
_CLIP = {"input": PIG, "note": "dist は「Distance」（切る面の位置。面の向き dir は初期値の X 方向）。dofill = 1 は切り口にふたをする。入力は、Test Geometry: Pig Head"}
_COPY = {"inputs": [{"type": "box", "parms": {"size": [0.12, 0.12, 0.12]}},
                    {**PIG, "after": [{"type": "scatter::2.0", "parms": {"npts": 200}}]}],
         "sweep": {"node": "in1_0", "parm": "npts", "from": 20, "to": 200},
         "note": "2 番目の入力は、豚の頭に Scatter で散らした点。点の数（npts = 20 → 200）を増やすと、コピーされる箱が増える"}
_BEND_NODE = {"input": TOY, "parms": {"bend": 70, **_BEND}, "sweep": {"parm": "bend", "from": 0, "to": 70},
              "note": "bend は「Bend Angle」（曲げる角度）。origin・dir・length は、曲げる範囲（ゴムのおもちゃの足元から、上へ高さ 1.66）"}

OVERRIDES: dict[str, dict] = {
    "sop/scatter": _SCATTER, "shelf/sop_scatter_2_0": _SCATTER,
    "sop/peak": {"input": PIG_N, "parms": {"dist": 0.12}, "sweep": {"parm": "dist", "from": 0.0, "to": 0.12}},
    "sop/polyreduce": _POLYREDUCE, "shelf/sop_polyreduce_2_0": _POLYREDUCE,
    "sop/smooth": _SMOOTH, "shelf/sop_smooth_2_0": _SMOOTH,
    "sop/clip": _CLIP, "shelf/sop_clip_2_0": _CLIP,
    "shelf/geometry_knife": {"input": PIG, "sweep": {"parm": "originy", "from": -1.3, "to": -0.35},
                             "note": "シェルフの Knife は、Clip を knife1 という名前で置く。ここでは切れ目が見えるよう、Keep を Above にし、少し傾けた平面で豚の頭を切る。動きは、平面の高さ（Origin の Y）を -1.3 から -0.35 へ上げる"},
    "sop/bound": {"input": TOY},
    "sop/copytopoints": _COPY, "shelf/geometry_copy": _COPY,
    "sop/shrinkwrap": {"input": TOY},
    "sop/pointsfromvolume": {"input": {**TOY, "after": [{"type": "isooffset"}]}, "note": "ゴムのおもちゃを IsoOffset でボリュームにして、その中に点を詰める"},
    "sop/twist": {"input": TOY, "parms": {"strength": 120, "paxis": 1}, "sweep": {"parm": "strength", "from": 0, "to": 120}},
    "shelf/geometry_twist": {"input": TOY, "parms": {"enabletwist": 1, "twist": 120, **_BEND},
                             "sweep": {"parm": "twist", "from": 0, "to": 120},
                             "note": "シェルフの Twist は、Bend を twist1 という名前で置き、Twist を入れて Bend を外す。ゴムのおもちゃの足元から上へ、高さ 1.66 の範囲を、Twist = 120 度ねじる"},
    "sop/bend": _BEND_NODE, "shelf/sop_bend": _BEND_NODE,
    # VEX: 形の変化（移動・拡大・回転・色）は、顔のある形の方が、向きも分かる
    "vex/scale": {"input": PIG, "see": "豚の頭が、横に広がり、縦につぶれる"},
    "vex/translate": {"input": PIG, "see": "豚の頭が、真上へ 0.8 動く"},
    "vex/relbbox": {"input": PIG, "see": "豚の頭が、形の大きさの中での位置に応じた色になる（x・y・z が、赤・緑・青に対応）"},
    "vex/ident": {"input": PIG, "see": "単位行列の値を変えて掛けるので、豚の頭が横に伸びて縦につぶれる"},
    "vex/matrix": {"input": PIG, "see": "移動の成分を書き換えた行列を掛けるので、豚の頭が 0.8 上がる"},
    "vex/outerproduct": {"input": PIG, "see": "豚の頭が、斜め 45 度の向きに引き伸ばされる（向き d への投影を 8 割混ぜた）"},
    "vex/vtransform": {"input": PIG, "see": "向き（右）に回転だけがかかって上向きになり、豚の頭が 0.8 上がる（移動の 5 は無視される）"},
    "vex/ntransform": {"input": PIG_N, "see": "法線を 90 度回した向きが色になる（赤と緑の位置が入れ替わる）"},
}

# 布が落ちる相手（名前は ball のまま。後ろのノードのつなぎ方を変えないため）
_COLLIDER = [{"name": "pig", "type": ["testgeometry_pighead"]},
             {"name": "ball", "type": ["xform"], "inputs": ["pig"], "parms": {"scale": 0.75, "t": [0, 0.5, 0]}}]
_CLOTH = {"size": [1.5, 1.5], "t": [0, 1.35, 0]}  # 布は、豚の頭が少し見える大きさにする
_CLOTH_NOTE = "板（布）を豚の頭（Test Geometry: Pig Head を Transform で 0.75 倍）の上に置き、Vellum Constraints（Cloth）をつけて、Vellum Solver で 40 フレーム動かす。豚の頭は、ぶつかる相手（3 番目の入力）"
CLOTH_KEYS = ("sop/vellumsolver", "shelf/dynamics_vellumcloth", "shelf/geometry_vellumsimplecloth")
for _key in CLOTH_KEYS:
    OVERRIDES[_key] = {"collider": True, "note": _CLOTH_NOTE}


def apply(recipes: list[dict]) -> None:
    """差し替えるレシピを、その場で書き換える（共有している定数は、書き換えないように、写してから）。"""
    for i, recipe in enumerate(recipes):
        change = OVERRIDES.get(recipe["key"])
        if change is None:
            continue
        new = copy.deepcopy(recipe)
        for field, value in change.items():
            if field != "collider":
                new[field] = copy.deepcopy(value)
        if "input" in change:
            new.pop("inputs", None)
        if change.get("collider"):
            nodes: list = []
            for node in new["graph"]["nodes"]:
                if node["name"] == "cloth":
                    node["parms"].update(copy.deepcopy(_CLOTH))
                nodes.extend(copy.deepcopy(_COLLIDER) if node["name"] == "ball" else [node])
            new["graph"]["nodes"] = nodes
        recipes[i] = new

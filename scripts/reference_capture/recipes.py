"""Reference の「適用前後」の撮影レシピ（2026-11-19）。1 件 = 1 ノード。hython_shot.py の説明を参照。

形:  Recipe(kind, key, type（候補の並び）, input（前の形）, parms（適用後の値）, sweep（動かすパラメータ）, graph（ノード図に描く名前）, keep（形に効かなくても書く値））
  撮る前に、parms の値を 1 つずつ初期値に戻して、形が変わらない値（効いていない値）があれば、撮らない（hython_shot.py。2026-11-21）
  ・key は、reference_data.catalog() のキー（例: sop/mountain）
  ・まず少数（検証用）。増やすときは、ここに足すだけ（撮影は capture.py が、全部のレシピに同じ手順で行う）
"""

from __future__ import annotations

from recipe_common import GRID, GRID_COARSE, SPHERE  # noqa: E402,F401
BOX_FLAT = {"type": "box", "parms": {"size": [2, 0.6, 1]}}  # 平たい箱（回すと、向きが変わったことが分かる）
OPEN_ARC = {"type": "circle", "parms": {"type": 1, "arc": 1, "angle": [0, 270], "divs": 32, "r": 1}}  # 多角形の開いた円弧（面を持たない線）

TALL_RIBBON = {"type": "grid", "parms": {"orient": 0, "size": [1.2, 3], "rows": 40, "cols": 6}}  # 縦に細かく分割した細長い板（円筒だと、ねじっても見た目が変わらない）

RECIPES: list[dict] = [
    {"kind": "node", "key": "sop/mountain", "type": ["mountain::2.0", "mountain"], "input": GRID,
     "parms": {"height": 1.2}, "sweep": {"parm": "height", "from": 0.0, "to": 1.2}},
    {"kind": "node", "key": "sop/scatter", "type": ["scatter::2.0", "scatter"], "input": GRID,
     "parms": {"npts": 800}, "sweep": {"parm": "npts", "from": 20, "to": 800}},
    {"kind": "node", "key": "sop/twist", "type": ["twist::2.0", "twist"], "input": TALL_RIBBON,
     "parms": {"strength": 160, "paxis": 1}, "sweep": {"parm": "strength", "from": 0, "to": 160}},
    {"kind": "node", "key": "sop/subdivide", "type": ["subdivide"], "input": {"type": "box", "parms": {}},
     "parms": {"iterations": 3}, "sweep": {"parm": "iterations", "from": 0, "to": 3}},
    {"kind": "node", "key": "sop/polyextrude", "type": ["polyextrude::2.0", "polyextrude"], "input": GRID,
     "parms": {"dist": 0.5}, "sweep": {"parm": "dist", "from": 0.0, "to": 0.5}},
    # 2026-11-20 に足した分。足す前に、`hython hython_shot.py <recipe.json> check x` で、cook が通り、前後で形が変わることを確かめる
    {"kind": "node", "key": "sop/xform", "type": ["xform"], "input": BOX_FLAT,
     "parms": {"r": [0, 50, 0]}, "sweep": {"parm": "ry", "from": 0, "to": 50}},
    {"kind": "node", "key": "sop/peak", "type": ["peak"], "input": SPHERE,
     "parms": {"dist": 0.4}, "sweep": {"parm": "dist", "from": 0.0, "to": 0.4}},
    {"kind": "node", "key": "sop/polyreduce", "type": ["polyreduce::2.0", "polyreduce"], "input": SPHERE,
     "parms": {"percentage": 3}, "sweep": {"parm": "percentage", "from": 100, "to": 3}},
    {"kind": "node", "key": "sop/color", "type": ["color"], "input": SPHERE,
     "parms": {"colortype": 1}, "note": 'colortype = 1 は、メニューの「Bounding Box」（形の大きさの中での位置で、色が変わる）'},
    {"kind": "node", "key": "sop/blast", "type": ["blast"], "input": GRID_COARSE,
     "parms": {"group": "0-49", "grouptype": 4}, "keep": ["grouptype"], "note": 'grouptype = 4 は、メニューの「Primitives」。group = 0-49 は、面の番号 0〜49（100 枚のうち、半分）を消す'},
    {"kind": "node", "key": "sop/delete", "type": ["delete"], "input": GRID_COARSE,
     "parms": {"group": "0-49", "entity": 0}, "note": 'entity = 0 は、メニューの「Primitives」。group = 0-49 は、面の番号 0〜49（100 枚のうち、半分）を消す（negate は初期値の「Delete Selected」）'},
    {"kind": "node", "key": "sop/polywire", "type": ["polywire"], "input": OPEN_ARC,
     "parms": {"radius": 0.06}, "sweep": {"parm": "radius", "from": 0.005, "to": 0.06}, "note": '入力の円弧は、circle の type = 1（Polygon）、arc = 1（Open Arc）、angle = 0〜270。面を持たない線を、radius の太さの管にする'},
    {"kind": "node", "key": "sop/boolean", "type": ["boolean::2.0", "boolean"],
     "inputs": [{"type": "box", "parms": {"size": [1.4, 1.4, 1.4]}}, {"type": "sphere", "parms": {"type": 2, "rows": 24, "cols": 48, "rad": [0.95, 0.95, 0.95]}}],
     "parms": {"booleanop": 2}, "sweep": {"node": "in1", "parm": "tx", "from": -2.4, "to": 0.0},
     "note": 'booleanop = 2 は、メニューの「Subtract」（A から B を引く）。箱から球をくりぬく。動きは、球（B）を、横から箱に近づける（球の tx = -2.4 → 0）'},
    {"kind": "node", "key": "sop/copytopoints", "type": ["copytopoints::2.0", "copytopoints"],
     "inputs": [{"type": "box", "parms": {"size": [0.25, 0.25, 0.25]}},
                {"type": "grid", "parms": {"rows": 10, "cols": 10, "size": [4, 4]}, "after": [{"type": "scatter::2.0", "parms": {"npts": 40}}]}],
     "parms": {}, "sweep": {"node": "in1_0", "parm": "npts", "from": 4, "to": 40},
     "note": '動きは、2 番目の入力の点の数（scatter の npts = 4 → 40）を増やし、箱がコピーされる数が増えるところを見せる'},
    {"kind": "node", "key": "sop/attribwrangle", "type": ["attribwrangle"], "input": GRID,
     "parms": {"snippet": "@P.y = sin(@P.x * 3.0) * 0.3;"},
     "note": "snippet は、パラメータ画面で「VEXpression」と表示される欄そのものの名前（別の欄ではない）。Run Over は初期値の Points のまま"},
    {"kind": "node", "key": "sop/pointjitter", "type": ["pointjitter"], "input": GRID,
     "parms": {"scale": 0.1}, "sweep": {"parm": "scale", "from": 0.0, "to": 0.1}},
    {"kind": "node", "key": "sop/attribnoise", "type": ["attribnoise::2.0", "attribnoise"],
     "input": {"type": "grid", "parms": {"rows": 60, "cols": 60, "size": [4, 4]}, "after": [{"type": "attribwrangle", "parms": {"snippet": "v@Cd = {1,1,1};"}}]},
     "parms": {"attribs": "P", "amplitudev": 0.4, "elementsize": 1.0}, "sweep": {"parm": "amplitudev", "from": 0.0, "to": 0.4},
     "note": "attribs = P は、ベクトルの属性。ベクトルのときに効くのは amplitudev（スカラー用の amplitude は、P のときは形に効かない）"},
    # 2026-11-21 に足した分（16 件）。足す前に、`hython hython_shot.py <recipe.json> check x` で、cook が通り、前後で形が変わり、値が全部効くことを確かめた
    {"kind": "node", "key": "sop/smooth", "type": ["smooth::2.0", "smooth"],
     "input": {"type": "grid", "parms": {"rows": 60, "cols": 60, "size": [4, 4]}, "after": [{"type": "pointjitter", "parms": {"scale": 0.12}}]},
     "parms": {"strength": 40}, "sweep": {"parm": "strength", "from": 0, "to": 40},
     "note": "入力は、grid の点を pointjitter でずらした、ざらざらの板。strength は、パラメータ画面で「Strength」と表示される値"},
    {"kind": "node", "key": "sop/bend", "type": ["bend"], "input": TALL_RIBBON,
     "parms": {"bend": 90, "dir": [0, 1, 0], "length": 3, "origin": [0, -1.5, 0]}, "sweep": {"parm": "bend", "from": 0, "to": 90},
     "note": "bend は「Bend Angle」（曲げる角度）。origin・dir・length は、曲げる範囲（縦長の板の下端から、上へ板の長さ 3）を決める"},
    {"kind": "node", "key": "sop/copyxform", "type": ["copyxform"], "input": {"type": "box", "parms": {"size": [0.4, 0.4, 0.4]}},
     "parms": {"ncy": 8, "t": [0.7, 0, 0], "r": [0, 0, 12]}, "sweep": {"parm": "ncy", "from": 1, "to": 8},
     "note": "ncy は「Total Number」（コピーの総数）。t・r は「Translate / Rotate」で、1 つ進むごとに足される移動と回転"},
    {"kind": "node", "key": "sop/attribblur", "type": ["attribblur"],
     "input": {"type": "grid", "parms": {"rows": 60, "cols": 60, "size": [4, 4]}, "after": [{"type": "attribwrangle", "parms": {"snippet": "v@Cd = @P.x > 0 ? {1,0,0} : {0,0,1};"}}]},
     "parms": {"attributes": "Cd", "iterations": 40}, "sweep": {"parm": "iterations", "from": 0, "to": 60},
     "note": "入力は、板の点に、x が正なら赤・負なら青の色（Cd）を付けたもの。attributes = Cd は、ぼかす属性の名前。iterations は「Blurring Iterations」（ぼかす回数）"},
    {"kind": "node", "key": "sop/attribtransfer", "type": ["attribtransfer"],
     "inputs": [{"type": "grid", "parms": {"rows": 80, "cols": 80, "size": [4, 4]}},
                {"type": "sphere", "parms": {"type": 2, "rows": 20, "cols": 40, "rad": [0.8, 0.8, 0.8]}, "after": [{"type": "attribwrangle", "parms": {"snippet": "v@Cd = set(@P.x*0.6+0.5, 0.2, 0.9-@P.x*0.6);"}}]}],
     "parms": {"thresholddist": 1.0}, "sweep": {"parm": "thresholddist", "from": 0.0, "to": 1.0},
     "note": "1 番目の入力が、色を受け取る板。2 番目の入力が、色（Cd）を持つ球。thresholddist は「Distance Threshold」で、球からこの距離より遠い点には、色を渡さない"},
    {"kind": "node", "key": "sop/attribcreate", "type": ["attribcreate::2.0", "attribcreate"], "input": GRID,
     "parms": {"name1": "Cd", "size1": 3, "value1v": [1, 0.25, 0.1]}, "sweep": {"parm": "value1v1", "from": 0.0, "to": 1.0},
     "note": "name1 = Cd は属性の名前、size1 = 3 は赤・緑・青の 3 成分、value1v は、その値（赤 1・緑 0.25・青 0.1）。Class は初期値の Point（点の属性）。動きは、赤の成分（value1v の 1 つ目）を 0 から 1 にする"},
    {"kind": "node", "key": "sop/attribdelete", "type": ["attribdelete"],
     "input": {"type": "grid", "parms": {"rows": 60, "cols": 60, "size": [4, 4]}, "after": [{"type": "attribwrangle", "parms": {"snippet": "v@Cd = set(@P.x*0.25+0.5, 0.3, @P.z*0.25+0.5);"}}]},
     "parms": {"ptdel": "Cd"},
     "note": "入力は、板の点に、位置で変わる色（Cd）を付けたもの。ptdel は、消す点の属性の名前（パラメータ画面の「Point Attributes」）。消えると、色のない（白い）板になる"},
    {"kind": "node", "key": "sop/mirror", "type": ["mirror"], "input": {"type": "box", "parms": {"size": [0.8, 0.8, 0.8], "t": [0.6, 1.0, 0]}},
     "parms": {"dir": [0, 1, 0]}, "sweep": {"parm": "dist", "from": 0.0, "to": -0.5},
     "note": "dir = (0, 1, 0) は、鏡の面の向き（上向き）。dist は「Distance」（鏡の面の位置）。「Keep Original」は初期値のオンなので、元の箱も残る"},
    {"kind": "node", "key": "sop/polybevel", "type": ["polybevel::3.0", "polybevel::2.0", "polybevel"], "input": {"type": "box", "parms": {}},
     "parms": {"offset": 0.2, "divisions": 3}, "sweep": {"parm": "offset", "from": 0.0, "to": 0.2},
     "note": "offset は「Distance」（面取りの幅）、divisions は「Divisions」（角を丸める分割数）"},
    {"kind": "node", "key": "sop/clip", "type": ["clip::2.0", "clip"], "input": SPHERE,
     "parms": {"dist": 0.2, "dofill": 1}, "sweep": {"parm": "dist", "from": -1.1, "to": 0.2},
     "note": "dist は「Distance」（切る面の位置。面の向き dir は初期値の X 方向）。dofill = 1 は「Fill Polygons along Clipping Plane」で、切り口にふたをする。Keep は初期値の「Primitives Above the Plane」（面より上の側を残す）"},
    {"kind": "node", "key": "sop/bound", "type": ["bound"], "input": SPHERE,
     "parms": {"minpad": [0.3, 0.3, 0.3], "maxpad": [0.3, 0.3, 0.3]},
     "note": "Bounding Type は初期値の「Box」。minpad・maxpad は「Lower Padding / Upper Padding」で、箱を各方向に広げる余白。元の形は、初期値（Keep Original オフ）のため残らず、囲む箱だけが出る"},
    {"kind": "node", "key": "sop/ripple", "type": ["ripple::2.0", "ripple"], "input": GRID,
     "parms": {"height": 0.4}, "sweep": {"parm": "height", "from": 0.0, "to": 0.4},
     "note": "height は「Wave Height」（波の高さ）。Orientation は初期値で、板の面（ZX 平面）に合っている"},
    {"kind": "node", "key": "sop/revolve", "type": ["revolve::2.0", "revolve"],
     "input": {"type": "line", "parms": {"origin": [0.5, -1, 0], "dir": [0.5, 1, 0], "dist": 2}},
     "parms": {"type": 1, "divs": 48}, "sweep": {"parm": "endangle", "from": 10, "to": 270},
     "note": "入力は、斜めの線。type = 1 は、メニューの「Open Arc」（一周せず、角度で止める）。angle の 2 つ目（endangle）が、回す終わりの角度で、10 度から 270 度まで動かす。divs は「Divisions」。回す軸は初期値の Y 軸"},
    {"kind": "node", "key": "sop/sweep", "type": ["sweep::2.0", "sweep"], "input": OPEN_ARC,
     "parms": {"surfaceshape": 1, "radius": 0.12}, "sweep": {"parm": "radius", "from": 0.01, "to": 0.12},
     "note": "入力の円弧は、circle の type = 1（Polygon）、arc = 1（Open Arc）、angle = 0〜270。surfaceshape = 1 は、メニューの「Round Tube」（初期値の「Second Input Cross Sections」は、2 番目の入力が要る）。radius は管の太さ"},
    {"kind": "node", "key": "sop/facet", "type": ["facet"], "input": SPHERE,
     "parms": {"unique": 1, "postnml": 1},
     "note": "unique = 1 は「Unique Points」（面ごとに点を分ける）、postnml = 1 は「Post-Compute Normals」（面の向きから、法線を計算し直す）。合わせると、球が面ごとに平らに見える（フラットシェーディング）"},
    {"kind": "node", "key": "sop/fractal", "type": ["fractal"], "input": GRID_COARSE,
     "parms": {"divs": 3, "scale": 0.3}, "sweep": {"parm": "scale", "from": 0.0, "to": 0.3},
     "note": "divs は「Divisions」（面を細かく割る回数）、scale は「Scale」（でこぼこの大きさ）。ずらす向きは、初期値の Y 方向"},
    # 2026-11-24 に足した分（8 件）。足す前に、`hython hython_shot.py <recipe.json> check x` で、cook が通り、前後で形が変わり、値が全部効くことを確かめた
    {"kind": "node", "key": "sop/pointwrangle", "type": ["pointwrangle"], "input": GRID,
     "parms": {"snippet": "@P.y = sin(@P.x * 3.0) * 0.3;"},
     "note": "snippet は、パラメータ画面で「VEXpression」と表示される欄そのものの名前。点ごとに実行されるので、@P.y は、その点の高さ"},
    {"kind": "node", "key": "sop/polycap", "type": ["polycap"], "input": {"type": "tube", "parms": {"type": 1, "cap": 0}}, "parms": {},
     "note": "入力は、両端のふたを付けていない（End Caps オフ）、多角形の筒。polycap は、開いている縁（穴）に、ふたの面を張る。パラメータは、初期値のまま"},
    {"kind": "node", "key": "sop/polyexpand2d", "type": ["polyexpand2d"], "input": GRID_COARSE,
     "parms": {"offset": 0.4}, "sweep": {"parm": "offset", "from": 0.0, "to": 0.4},
     "note": "入力は、10 x 10 の板。offset は「Offset」で、板の縁を、外へ広げる幅"},
    {"kind": "node", "key": "sop/polyfill", "type": ["polyfill"],
     "input": {"type": "grid", "parms": {"rows": 10, "cols": 10, "size": [3, 3]}, "after": [{"type": "blast", "parms": {"group": "39 40 48 49", "grouptype": 4}}]},
     "parms": {},
     "note": "入力は、10 x 10 の点の板（面は 9 x 9 = 81 枚）の、真ん中の 4 枚の面（39・40・48・49）を blast（grouptype = 4 は、メニューの「Primitives」）で取り除いた、穴のある板。polyfill は、その穴を、面で埋める。パラメータは、初期値のまま"},
    {"kind": "node", "key": "sop/ray", "type": ["ray"],
     "inputs": [{"type": "grid", "parms": {"rows": 50, "cols": 50, "size": [2.4, 2.4], "ty": 1.2}}, {"type": "sphere", "parms": {"type": 2, "rows": 24, "cols": 48}}],
     "parms": {"method": 0},
     "note": "1 番目の入力が、球の上に置いた板（grid の ty = 1.2）。2 番目の入力が、球。method = 0 は、メニューの「Minimum Distance」（1 番目の点を、2 番目の入力の表面の、いちばん近い位置へ移す。初期値の「Project Rays」は、法線の向きに光線を飛ばす）。出力に残るのは、移された 1 番目の入力（板）だけで、2 番目の入力の球は、出力に含まれない。板が、球の上半分の形に、かぶさる"},
    {"kind": "node", "key": "sop/skin", "type": ["skin"],
     "input": {"type": "circle", "parms": {"type": 1, "divs": 24, "r": 1}, "after": [{"type": "copyxform", "parms": {"ncy": 4, "t": [0, 0, 0.6], "s": [0.85, 0.85, 0.85]}}]},
     "parms": {},
     "note": "入力は、円（circle の type = 1 は多角形）を、copyxform で 4 個、少しずつ小さくしながら、奥へ並べたもの。skin は、その輪を、順につなぐ面を張る。パラメータは、初期値のまま"},
    {"kind": "node", "key": "sop/carve", "type": ["carve"], "input": OPEN_ARC,
     "parms": {"firstu": 1, "secondu": 1, "domainu1": 0.25, "domainu2": 0.75}, "sweep": {"parm": "domainu2", "from": 1.0, "to": 0.75},
     "note": "入力は、開いた円弧（circle の type = 1、arc = 1、angle = 0〜270）。firstu・secondu は、最初・最後の位置を使うスイッチ（オン）。domainu1・domainu2 は、残す範囲の始まりと終わり（0〜1）。動きは、domainu2 を 1 から 0.75 に下げて、残る範囲が短くなるところ"},
    {"kind": "node", "key": "sop/convertline", "type": ["convertline"], "input": {"type": "box", "parms": {}}, "parms": {},
     "note": "入力は、初期値の箱。convertline は、面（ポリゴン）を、その縁を通る線（ポリライン）に置き換える。パラメータは、初期値のまま"},
]

# VEX の関数（recipes_vex.py）を足す
from recipes_vex import VEX_RECIPES  # noqa: E402

RECIPES.extend(VEX_RECIPES)

# 実例が空欄だった VEX の関数（recipes_vex_fill.py。2026-12-23）
from recipes_vex_fill import VEX_FILL  # noqa: E402

RECIPES.extend(VEX_FILL)


# シミュレーション（recipes_sim.py）を足す
from recipes_sim import build as _build_sim  # noqa: E402

RECIPES.extend(_build_sim())

# ノード・VEX の追加分（recipes_more.py）を足す
from recipes_more import build as _build_more  # noqa: E402

RECIPES.extend(_build_more())

# Vellum・RBD・ライト（recipes_dyn.py）を足す
from recipes_dyn import build as _build_dyn  # noqa: E402

RECIPES.extend(_build_dyn())

# VOP（recipes_vop.py）を足す
from recipes_vop import build as _build_vop  # noqa: E402

RECIPES.extend(_build_vop())

# LOP（recipes_lop.py）を足す
from recipes_lop import build as _build_lop  # noqa: E402

RECIPES.extend(_build_lop())

# COP（recipes_cop.py）を足す
from recipes_cop import build as _build_cop  # noqa: E402

RECIPES.extend(_build_cop())

# DOP（recipes_dop.py）を足す
from recipes_dop import build as _build_dop  # noqa: E402

RECIPES.extend(_build_dop())

# Pyro のシェルフツール（recipes_pyro.py。Houdini 付属のツールのレシピを、そのまま動かす）を足す
from recipes_pyro import build as _build_pyro  # noqa: E402

RECIPES.extend(_build_pyro())

# FLIP・POP（recipes_particles.py）を足す
from recipes_particles import build as _build_particles  # noqa: E402

RECIPES.extend(_build_particles())

# シェルフツール（recipes_shelf.py）を足す（同じ働きのノードのレシピを使う）。ノードのレシピが全部そろってから（いちばん最後に）
from recipes_shelf import build as _build_shelf  # noqa: E402

_have = {r["key"] for r in RECIPES}
RECIPES.extend(r for r in _build_shelf(RECIPES) if r["key"] not in _have)

# 形の変化が分かりやすい例は、入力を testGeometry に差し替える（recipes_testgeo.py）。全部のレシピがそろってから
from recipes_testgeo import apply as _use_test_geometry  # noqa: E402

_use_test_geometry(RECIPES)

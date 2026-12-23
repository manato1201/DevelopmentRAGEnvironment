"""実例が空欄だった VEX の関数の撮影レシピ（2026-12-23）。recipes.py から読み込まれる。形は recipes_vex.py と同じ。

追加の欄:
  ・source … 実例の文に出す、入力の説明（属性やグループを付けた入力は、ノードの名前だけでは伝わらないため）
  ・spare  … chf などが読む、追加のパラメータ（VEXpression の欄の右のボタンで作るもの）。{名前: 値}。値の型で、欄の種類が決まる
  ・example … 実例の文を、そのまま指定する（つなぎ方を書くレシピ = graph は、1 つの式では説明できない）
戻り値の無い関数など、画面が変わらないものは、撮らずに、コードだけを VEX_TEXT_ONLY に書く。
"""

from __future__ import annotations

from recipe_common import GRID, GRID_COARSE, SPHERE  # noqa: E402
from recipes_vex import BOX_FLAT, SCATTER30, SPHERE_SMALL, V  # noqa: E402


def _with(base: dict, snippet: str, run_over: int | None = None) -> dict:
    parms: dict = {"snippet": snippet}
    if run_over is not None:
        parms["class"] = run_over
    return {**base, "after": [{"type": "attribwrangle", "parms": parms}]}


GRID40 = {"type": "grid", "parms": {"rows": 40, "cols": 40, "size": [4, 4]}}
HEIGHT = _with(GRID40, "f@height = sin(@P.x * 3.0) * 0.4 + 0.4;")
HEIGHT_SRC = "板（Grid）に、Attribute Wrangle で点の属性 height（波の形の値）を付けたもの"
NAMED = _with(GRID40, 's@name = (@P.x < 0) ? "left" : "right";')
NAMED_SRC = "板（Grid）の左半分に name = left、右半分に name = right を付けたもの"
PIECES = _with(GRID40, 's@name = sprintf("piece%d", int(fit(@P.x, -2.0, 2.0, 0.0, 2.999)));')
PIECES_SRC = "板（Grid）を左右に 3 つに分けて、name = piece0・piece1・piece2 を付けたもの"
SIDES = _with(GRID40, 's@name = (@P.x < -1.0) ? "small" : "big";')
SIDES_SRC = "板（Grid）の左の 4 分の 1 に name = small、残りに name = big を付けたもの"
BY_ID = _with(GRID_COARSE, "i@id = @ptnum;")
BY_ID_SRC = "板（Grid、10 × 10 点）に、点の属性 id（点の番号）を付けたもの"
BY_NAME = _with(GRID_COARSE, 's@name = sprintf("p%d", @ptnum);')
BY_NAME_SRC = "板（Grid、10 × 10 点）の各点に、name = p0・p1・… を付けたもの"
GROUP_PT = _with(GRID40, "i@group_right = @P.x > 0.5;")
GROUP_PT_SRC = "板（Grid）の右の方の点を、ポイントグループ right にしたもの"
GROUP_PR = _with(GRID_COARSE, "i@group_center = length(@P) < 1.0;", 1)
GROUP_PR_SRC = "板（Grid）の中央の面を、プリミティブグループ center にしたもの"
DETAIL = _with(GRID40, "f@lift = 0.8;", 0)
DETAIL_SRC = "板（Grid）に、Detail の属性 lift = 0.8 を付けたもの"
PRIM = _with(GRID_COARSE, "f@rise = (@primnum % 9) / 9.0;", 1)
PRIM_SRC = "板（Grid）の各面に、面の属性 rise（0〜1 の値）を付けたもの"
VERTEX = _with(GRID_COARSE, "f@w = rand(@vtxnum);", 3)
VERTEX_SRC = "板（Grid）の各頂点に、頂点の属性 w（ばらばらの値）を付けたもの"
NOCOLOR_COARSE = GRID_COARSE
PRIM_SPHERE = {"type": "sphere", "parms": {}}  # 1 枚のプリミティブの球（primintrinsic の transform を変えられる）
UV_SOURCE = _with({"type": "grid", "parms": {"rows": 40, "cols": 40, "size": [4, 4], "t": [0, 1.2, 0]}}, "v@uv = set(fit(@P.x, -2.0, 2.0, 0.0, 1.0), fit(@P.z, -2.0, 2.0, 0.0, 1.0), 0);\nv@Cd = hsvtorgb(v@uv.x, 1.0, 1.0);")
VOLUME = {"type": "volume", "parms": {"size": [5, 5, 5]}, "after": [{"type": "volumewrangle", "parms": {"snippet": "@density = 3.0 - length(@P);"}}]}

SPARE_NOTE = "ch で始まる欄は、VEXpression の欄の右にある「パラメータを作る」ボタンで追加してから、値を入れます"

STEPS = "int i = int(fit(@P.x, -2.0, 2.0, 0.0, len(h) - 0.001));\n@P.y = h[i];"  # 配列の中身を、左から順の段の高さにする


def P(name: str, snippet: str, see: str, input: dict | None = None, source: str = "", run_over: int | None = None, **extra) -> dict:
    """V に、入力の説明と Run Over を足したもの。"""
    if run_over is not None:
        extra["parms"] = {"snippet": snippet, "class": run_over}
        extra["keep"] = ["class"]
    recipe = V(name, snippet, see, input, **extra)
    if source:
        recipe["source"] = source
    return recipe


def G(name: str, nodes: list, node: str, see: str, example: str) -> dict:
    """つなぎ方を書くレシピ（グループ・Detail の属性のように、次のノードで使うと結果が見えるもの）。"""
    return {"kind": "vex", "key": f"vex/{name}", "type": ["attribwrangle"], "parms": {}, "see": see, "example": example,
            "graph": {"nodes": nodes, "node": node, "before": nodes[0]["name"]}}


def _grid_node(rows: int = 40) -> dict:
    return {"name": "grid1", "type": "grid", "parms": {"rows": rows, "cols": rows, "size": [4, 4]}}


def _wrangle(name: str, source: str, snippet: str, run_over: int | None = None) -> dict:
    parms: dict = {"snippet": snippet}
    if run_over is not None:
        parms["class"] = run_over
    return {"name": name, "type": "attribwrangle", "inputs": [source], "parms": parms}


VEX_FILL: list[dict] = [
    # --- 属性を作る・読む ---
    P("addattrib", 'addattrib(0, "point", "Cd", {1.0, 0.5, 0.0});', "板の全部の点に、色の属性 Cd が追加され、初期値のオレンジになる"),
    P("attribsize", 'string name = (@P.x < 0) ? "height" : "P";\n@P.y = attribsize(0, "point", name) * 0.3;', "左半分は低く、右半分は 3 倍高くなる（height は値が 1 個、P は 3 個）", HEIGHT, HEIGHT_SRC),
    P("pointattribsize", 'string name = (@P.x < 0) ? "height" : "P";\n@P.y = pointattribsize(0, name) * 0.3;', "左半分は低く、右半分は 3 倍高くなる（height は値が 1 個、P は 3 個）", HEIGHT, HEIGHT_SRC),
    P("getattrib", 'int ok;\nfloat h = getattrib(0, "point", "height", @ptnum, ok);\nif (ok) {\n    @P.y = h;\n}', "属性 height の値がそのまま高さになり、板が波打つ", HEIGHT, HEIGHT_SRC),
    P("pointattrib", 'int ok;\nfloat h = pointattrib(0, "height", @ptnum, ok);\nif (ok) {\n    @P.y = h;\n}', "属性 height の値がそのまま高さになり、板が波打つ", HEIGHT, HEIGHT_SRC),
    P("hasattrib", 'if (hasattrib(0, "point", "height")) {\n    @P.y = f@height;\n}', "属性 height があるときだけ高さに使うので、板が波打つ", HEIGHT, HEIGHT_SRC),
    P("haspointattrib", 'if (haspointattrib(0, "height")) {\n    @P.y = point(0, "height", @ptnum);\n}', "点の属性 height があるときだけ高さに使うので、板が波打つ", HEIGHT, HEIGHT_SRC),
    P("detail", 'float lift = detail(0, "lift");\n@P.y = lift * smooth(-2.0, 2.0, @P.x);', "Detail の値 0.8 を読んで、右へ行くほどその高さまで上がる", DETAIL, DETAIL_SRC),
    P("detailattrib", 'int ok;\nfloat lift = detailattrib(0, "lift", 0, ok);\nif (ok) {\n    @P.y = lift * smooth(-2.0, 2.0, @P.x);\n}', "Detail の値を読めたときだけ、右へ行くほど高くなる", DETAIL, DETAIL_SRC),
    P("hasdetailattrib", 'if (hasdetailattrib(0, "lift")) {\n    float lift = detail(0, "lift");\n    @P.y = lift * smooth(-2.0, 2.0, @P.x);\n}', "Detail の属性があるときだけ、右へ行くほど高くなる", DETAIL, DETAIL_SRC),
    P("prim", 'float r = prim(0, "rise", @primnum);\nv@Cd = hsvtorgb(r, 1.0, 1.0);', "面の属性 rise の値に応じて、面ごとに色が変わる", PRIM, PRIM_SRC, run_over=1),
    P("primattrib", 'int ok;\nfloat r = primattrib(0, "rise", @primnum, ok);\nif (ok) {\n    v@Cd = set(r, 0.2, 1.0 - r);\n}', "面の属性 rise が大きい面ほど赤く、小さい面ほど青くなる", PRIM, PRIM_SRC, run_over=1),
    P("hasprimattrib", 'if (hasprimattrib(0, "rise")) {\n    float r = prim(0, "rise", @primnum);\n    v@Cd = hsvtorgb(r, 1.0, 1.0);\n}', "面の属性があるときだけ、面ごとに色が付く", PRIM, PRIM_SRC, run_over=1),
    P("vertex", 'float w = vertex(0, "w", @primnum, 0);\nv@Cd = hsvtorgb(w, 1.0, 1.0);', "各面の 1 番目の頂点の値 w が、その面の色になる", VERTEX, VERTEX_SRC, run_over=1),
    P("vertexattrib", 'int ok;\nint v = vertexindex(0, @primnum, 0);\nfloat w = vertexattrib(0, "w", v, ok);\nif (ok) {\n    v@Cd = hsvtorgb(w, 1.0, 1.0);\n}', "各面の 1 番目の頂点の値 w が、その面の色になる", VERTEX, VERTEX_SRC, run_over=1),
    P("findattribval", 'if (@ptnum == findattribval(0, "point", "id", 55)) {\n    @P.y = 1.0;\n}', "id が 55 の点だけが、上に引き出される", BY_ID, BY_ID_SRC),
    P("findattribvalcount", 'int n = findattribvalcount(0, "point", "name", s@name);\n@P.y = n * 0.0005;', "同じ name の点が多い側ほど高くなる（small は低く、big は高い）", SIDES, SIDES_SRC),
    P("nuniqueval", 'int n = nuniqueval(0, "point", "name");\n@P.y = n * 0.3 * smooth(-2.0, 2.0, @P.x);', "name の種類の数（3）に比例した高さまで、右へ行くほど上がる", PIECES, PIECES_SRC),
    P("uniqueval", 'string second = uniqueval(0, "point", "name", 1);\nif (s@name == second) {\n    @P.y = 0.6;\n}', "2 番目の name（piece1）の部分だけが持ち上がる", PIECES, PIECES_SRC),
    P("uniquevals", 'string names[] = uniquevals(0, "point", "name");\n@P.y = find(names, s@name) * 0.3;', "name の並び順がそのまま段の高さになる（3 段）", PIECES, PIECES_SRC),
    P("nametopoint", 'if (@ptnum == nametopoint(0, "p55")) {\n    @P.y = 1.0;\n}', "name が p55 の点だけが、上に引き出される", BY_NAME, BY_NAME_SRC),
    # --- グループ・数 ---
    P("npointsgroup", 'if (inpointgroup(0, "right", @ptnum)) {\n    @P.y = npointsgroup(0, "right") / float(@numpt) * 2.0;\n}', "グループ right の点だけが、グループが全体に占める割合の高さまで上がる", GROUP_PT, GROUP_PT_SRC),
    P("inprimgroup", 'if (inprimgroup(0, "center", @primnum)) {\n    v@Cd = {1.0, 0.3, 0.1};\n}', "グループ center の面だけがオレンジになる", GROUP_PR, GROUP_PR_SRC, run_over=1),
    P("nprimitivesgroup", 'if (inprimgroup(0, "center", @primnum)) {\n    float ratio = nprimitivesgroup(0, "center") / float(nprimitives(0));\n    v@Cd = set(1.0, ratio, 0.0);\n}', "グループ center の面に、面の割合を混ぜた色が付く", GROUP_PR, GROUP_PR_SRC, run_over=1),
    P("nprimitives", "v@Cd = hsvtorgb(@primnum / float(nprimitives(0)), 1.0, 1.0);", "面の番号順に、色相が 1 周する", NOCOLOR_COARSE, run_over=1),
    P("nvertices", "float ratio = nvertices(0) / float(@numpt);\n@P.y = ratio * 0.3 * smooth(-2.0, 2.0, @P.x);", "頂点の数と点の数の比（約 4）に比例した高さまで、右へ行くほど上がる"),
    G("setpointgroup", [_grid_node(), _wrangle("make_group", "grid1", 'setpointgroup(0, "right", @ptnum, @P.x > 0);'),
                        {"name": "blast1", "type": "blast", "inputs": ["make_group"], "parms": {"group": "right"}}], "blast1",
      "作ったグループ right を Blast で消すので、板の右半分が無くなる",
      'Attribute Wrangle（Run Over は Points）に setpointgroup(0, "right", @ptnum, @P.x > 0); と書き、後ろに Blast をつないで Group に right を指定します。入力は、板（Grid）です。'),
    G("setprimgroup", [_grid_node(10), _wrangle("make_group", "grid1", 'setprimgroup(0, "center", @primnum, length(@P) < 1.0);', 1),
                       {"name": "blast1", "type": "blast", "inputs": ["make_group"], "parms": {"group": "center"}}], "blast1",
      "作ったグループ center を Blast で消すので、板の中央に穴が開く",
      'Attribute Wrangle（Run Over は Primitives）に setprimgroup(0, "center", @primnum, length(@P) < 1.0); と書き、後ろに Blast をつないで Group に center を指定します。入力は、板（Grid）です。'),
    G("setdetailattrib", [_grid_node(), _wrangle("write", "grid1", 'setdetailattrib(0, "lift", 0.8);', 0),
                          _wrangle("read", "write", 'float lift = detail(0, "lift");\n@P.y = lift * smooth(-2.0, 2.0, @P.x);')], "read",
      "書き込んだ Detail の値を次のノードで読むので、右へ行くほど高くなる",
      'Attribute Wrangle（Run Over は Detail）に setdetailattrib(0, "lift", 0.8); と書き、次の Attribute Wrangle で float lift = detail(0, "lift"); @P.y = lift * smooth(-2.0, 2.0, @P.x); と読みます。入力は、板（Grid）です。'),
    # --- 面・頂点のつながり ---
    P("primpoints", "int pts[] = primpoints(0, @primnum);\nv@Cd = hsvtorgb(pts[0] / float(npoints(0)), 1.0, 1.0);", "各面の 1 番目の点の番号に応じて、面の色が順に変わる", GRID_COARSE, run_over=1),
    P("primvertices", "int vtx[] = primvertices(0, @primnum);\nv@Cd = hsvtorgb(vtx[0] / float(nvertices(0)), 1.0, 1.0);", "各面の 1 番目の頂点の番号に応じて、面の色が順に変わる", GRID_COARSE, run_over=1),
    P("vertexindex", "int v = vertexindex(0, @primnum, 0);\nv@Cd = hsvtorgb(v / float(nvertices(0)), 1.0, 1.0);", "面の中の 0 番目の頂点が、全体では何番かに応じて色が変わる", GRID_COARSE, run_over=1),
    P("vertexpoint", "int v = vertexindex(0, @primnum, 0);\nint pt = vertexpoint(0, v);\nv@Cd = hsvtorgb(pt / float(npoints(0)), 1.0, 1.0);", "頂点がつながっている点の番号に応じて、面の色が変わる", GRID_COARSE, run_over=1),
    P("vertexprim", "int v = pointvertex(0, @ptnum);\nint face = vertexprim(0, v);\nv@Cd = hsvtorgb(face / float(nprimitives(0)), 1.0, 1.0);", "各点が、自分を使っている面の番号の色になる", GRID_COARSE),
    P("vertexnext", "int count = 0;\nint v = pointvertex(0, @ptnum);\nwhile (v >= 0) {\n    count++;\n    v = vertexnext(0, v);\n}\n@P.y = count * 0.2;", "点を共有する頂点の数が高さになる（角は低く、縁は中くらい、内側は高い）", GRID_COARSE),
    P("vertexprev", "int first = pointvertex(0, @ptnum);\nint second = vertexnext(0, first);\nif (second >= 0 && vertexprev(0, second) == first) {\n    v@Cd = {0.2, 0.5, 1.0};\n} else {\n    v@Cd = {1.0, 0.2, 0.1};\n}", "次の頂点から戻ると元の頂点になる点は青、次の頂点が無い角の点は赤になる", GRID_COARSE),
    P("pointprims", "int faces[] = pointprims(0, @ptnum);\n@P.y = len(faces) * 0.2;", "点を使っている面の数が高さになる（角 1、縁 2、内側 4）", GRID_COARSE),
    P("pointvertices", "int vtx[] = pointvertices(0, @ptnum);\nv@Cd = hsvtorgb(len(vtx) / 5.0, 1.0, 1.0);", "点につながる頂点の数で色が分かれる（角・縁・内側）", GRID_COARSE),
    P("neighbour", "int n = neighbour(0, @ptnum, 0);\nif (n >= 0) {\n    vector other = point(0, \"P\", n);\n    @P.y = other.x * 0.3;\n}", "1 番目の隣の点の x が高さになり、板がほぼまっすぐ傾く", GRID),
    P("setvertexpoint", "int pt = addpoint(0, {0.0, 1.2, 0.0});\nsetvertexpoint(0, 40, 0, pt);", "中央付近の面の角が 1 つ、上に作った新しい点につなぎ替わり、面が持ち上がる", GRID_COARSE, run_over=0),
    P("addvertex", 'int line = addprim(0, "polyline");\nfor (int i = 0; i < 20; i++) {\n    int pt = addpoint(0, set(-1.5 + i * 0.16, 0.5 + sin(i * 0.8) * 0.3, 0));\n    addvertex(0, line, pt);\n}', "板の上に、波の形の線ができる（線に、頂点を 1 つずつ足した）", GRID_COARSE, run_over=0),
    P("primintrinsic", 'float area = primintrinsic(0, "measuredarea", @primnum);\nv@Cd = hsvtorgb(fit(area, 0.0, 0.006, 0.66, 0.0), 1.0, 1.0);', "面積が大きい面は赤、小さい面（上下の端）は青になる", SPHERE, run_over=1),
    P("setprimintrinsic", 'matrix3 m = ident();\nscale(m, {1.5, 0.5, 1.5});\nsetprimintrinsic(0, "transform", @primnum, m);', "プリミティブの球が、横に広がってつぶれる", PRIM_SPHERE, run_over=1),
    P("primuv", 'int face = @ptnum % nprimitives(1);\n@P = primuv(1, "P", face, {0.5, 0.5, 0.0});', "板の点が、2 番目の入力の球の、面の中央へ移る", inputs=[GRID, SPHERE_SMALL], source=""),
    P("uvsample", 'vector uv = set(fit(@P.z, -2.0, 2.0, 0.0, 1.0), fit(@P.x, -2.0, 2.0, 0.0, 1.0), 0);\nv@Cd = uvsample(1, "Cd", "uv", uv);', "2 番目の入力の虹色を uv の位置で読むので、色の並びの向きが入れ替わる", inputs=[GRID, UV_SOURCE], source="1 番目の入力は、板（Grid）。2 番目の入力は、uv と虹色（Cd）を付けた板です。"),
    P("volumegradient", "vector g = volumegradient(1, 0, @P);\n@P += normalize(g) * 0.6;", "板の点が、値が大きくなる向き（中心）へ寄る", inputs=[GRID, VOLUME], source="1 番目の入力は、板（Grid）。2 番目の入力は、中心ほど値が大きいボリュームです。"),
    P("getpointbbox", "vector mn, mx;\ngetpointbbox(0, mn, mx);\n@P.y = fit(@P.x, mn.x, mx.x, 0.0, 1.5);", "板の点の範囲（左端〜右端）を調べて、左から右へ傾ける"),
    # --- 点群 ---
    P("pciterate", 'int h = pcopen(1, "P", @P, 1.0, 30);\nfloat total = 0;\nwhile (pciterate(h)) {\n    vector p;\n    pcimport(h, "P", p);\n    total += 1.0 - distance(@P, p);\n}\npcclose(h);\n@P.y = total * 0.25;', "2 番目の入力の点の近くほど、なめらかに盛り上がる", inputs=[GRID, SCATTER30], source="1 番目の入力は、板（Grid）。2 番目の入力は、板に散らした点（Scatter、30 個）です。"),
    P("pcnumfound", 'int h = pcopen(1, "P", @P, 0.6, 30);\n@P.y = pcnumfound(h) * 0.2;\npcclose(h);', "半径 0.6 の中で見つかった点の数が、段の高さになる", inputs=[GRID, SCATTER30], source="1 番目の入力は、板（Grid）。2 番目の入力は、板に散らした点（Scatter、30 個）です。"),
    # --- パラメータを読む ---
    P("chf", '@P.y = sin(@P.x * chf("freq")) * 0.3;', "追加した欄 freq の値で、波の細かさが変わる", spare={"freq": 3.0}, sweep={"parm": "freq", "from": 1.0, "to": 5.0}, note=SPARE_NOTE),
    P("chi", '@P.y = floor(fit(@P.x, -2.0, 2.0, 0.0, chi("steps") - 0.001)) * 0.25;', "追加した欄 steps の数だけ、段ができる", spare={"steps": 4}, sweep={"parm": "steps", "from": 2, "to": 6}, note=SPARE_NOTE),
    P("chv", '@P += chv("offset") * smooth(-2.0, 2.0, @P.x);', "追加した欄 offset の向きへ、右の方ほど大きく動く", spare={"offset": [0.0, 1.0, 0.0]}, note=SPARE_NOTE),
    P("chp", 'vector4 v = chp("values");\n@P.y = v.y * smooth(-2.0, 2.0, @P.x);', "4 つの値を持つ欄の 2 番目（y）が、右端の高さになる", spare={"values": [0.0, 1.0, 0.0, 0.0]}, note=SPARE_NOTE),
    P("chs", 'if (chs("side") == "right" && @P.x > 0) {\n    @P.y = 0.6;\n}', "追加した欄 side に right と書くと、右半分だけが持ち上がる", spare={"side": "right"}, note=SPARE_NOTE),
    P("chramp", 'float u = fit(@P.x, -2.0, 2.0, 0.0, 1.0);\n@P.y = chramp("shape", u) * 0.8;', "追加したグラフ shape の曲線が、そのまま板の断面になる", spare={"shape": {"ramp": [[0.0, 0.0], [0.25, 1.0], [0.6, 0.2], [1.0, 0.8]]}}, note=SPARE_NOTE),
    # --- 配列 ---
    P("append", "float h[] = {0.0, 0.3};\nappend(h, 0.6);\nappend(h, 0.9);\n" + STEPS, "後ろに 2 つ足したので、4 段の階段になる"),
    P("push", "float h[];\npush(h, 0.2);\npush(h, 0.5);\npush(h, 0.9);\n" + STEPS, "空の配列に 3 つ足した順に、3 段になる"),
    P("array", "float h[] = array(0.1, 0.8, 0.3, 0.6);\n" + STEPS, "並べた値の順に、高さの違う 4 段になる"),
    P("insert", "float h[] = {0.1, 0.9};\ninsert(h, 1, 0.4);\n" + STEPS, "真ん中に 0.4 を差し込んだので、3 段になる"),
    P("pop", "float h[] = {0.2, 0.5, 0.9};\nfloat last = pop(h);\nif (@P.x > 0) {\n    @P.y = last;\n} else {\n    @P.y = len(h) * 0.15;\n}", "右は取り出した末尾の値（0.9）、左は残った個数（2）の高さになる"),
    P("removeindex", "float h[] = {0.1, 0.9, 0.4};\nremoveindex(h, 1);\n" + STEPS, "1 番目（0.9）を取り除いたので、低い 2 段だけになる"),
    P("removevalue", "float h[] = {0.2, 0.9, 0.5};\nremovevalue(h, 0.9);\n" + STEPS, "値 0.9 を取り除いたので、2 段だけになる"),
    P("resize", "float h[] = {0.3, 0.6};\nresize(h, 4, 0.9);\n" + STEPS, "4 個に広げて、増えた分を 0.9 で埋めたので、右の 2 段が同じ高さになる"),
    P("reverse", "float h[] = {0.1, 0.4, 0.9};\nh = reverse(h);\n" + STEPS, "順番を逆にしたので、左が高く右が低い 3 段になる"),
    P("slice", "float all[] = {0.1, 0.3, 0.5, 0.7, 0.9};\nfloat h[] = slice(all, 1, 4);\n" + STEPS, "5 個のうち 1〜3 番目だけを切り出すので、3 段になる"),
    P("sort", "float h[] = {0.7, 0.2, 0.9, 0.4};\nh = sort(h);\n" + STEPS, "小さい順に並べ替わるので、右へ上がる 4 段になる"),
    P("isvalidindex", "float h[] = {0.2, 0.5, 0.8};\nint i = int(fit(@P.x, -2.0, 2.0, 0.0, 4.999));\nif (isvalidindex(h, i)) {\n    @P.y = h[i];\n} else {\n    v@Cd = {1.0, 0.2, 0.1};\n}", "配列にある番号の列は段になり、範囲外の番号の列は赤くなる"),
    P("foreach", "float freqs[] = {1.0, 3.0, 7.0};\nforeach (float f; freqs) {\n    @P.y += sin(@P.x * f) * 0.4 / f;\n}", "3 つの波が順に足されて、細かいでこぼこのある波になる"),
    # --- 文字列 ---
    P("atof", 'string s = (@P.x < 0) ? "0.2" : "0.9";\n@P.y = atof(s);', "文字を小数に変えて高さにするので、左は低く右は高い"),
    P("atoi", 'string s = (@P.x < 0) ? "1" : "3";\n@P.y = atoi(s) * 0.3;', "文字を整数に変えて高さにするので、右が左の 3 倍になる"),
    P("itoa", "string s = itoa(@ptnum);\n@P.y = strlen(s) * 0.4;", "点の番号の桁数が高さになる（番号が大きいほど段が上がる）", GRID40),
    P("concat", 'string s = concat("a", (@P.x > 0) ? "bcd" : "");\n@P.y = strlen(s) * 0.2;', "文字をつないだ右側は 4 文字になり、左より高くなる"),
    P("strlen", 'string words[] = {"a", "abc", "abcde", "abcdefg"};\nint i = int(fit(@P.x, -2.0, 2.0, 0.0, 3.999));\n@P.y = strlen(words[i]) * 0.12;', "文字数が多い列ほど高い、4 段になる"),
    P("len", 'int counts[] = {1, 2, 3, 4, 5};\nint n = int(fit(@P.x, -2.0, 2.0, 1.0, 5.0));\n@P.y = len(slice(counts, 0, n)) * 0.2;', "切り出した配列の要素の数が、段の高さになる"),
    P("join", 'string parts[] = {"a", "b", "c"};\nstring s = join(parts, (@P.x > 0) ? "--" : "");\n@P.y = len(s) * 0.12;', "区切りを入れた右側は文字が増えて、左より高くなる"),
    P("split", 'string s = (@P.x < 0) ? "a b" : "a b c d";\nstring words[] = split(s);\n@P.y = len(words) * 0.2;', "空白で分けた単語の数が高さになる（左は 2、右は 4）"),
    P("strip", 'string s = (@P.x < 0) ? "   a   " : "abcdef";\n@P.y = strlen(strip(s)) * 0.12;', "前後の空白を取るので、左は 1 文字分の低さになる"),
    P("sprintf", 'string s = sprintf("p%d_%s", @ptnum, (@P.x > 0) ? "right" : "L");\n@P.y = strlen(s) * 0.08;', "組み立てた文字の長さが高さになり、右側が一段高くなる", GRID40),
    P("find", 'if (find(s@name, "ri") >= 0) {\n    @P.y = 0.6;\n}', "name に ri を含む右側だけが持ち上がる", NAMED, NAMED_SRC),
    P("startswith", 'if (startswith(s@name, "r")) {\n    @P.y = 0.6;\n}', "name が r で始まる右側だけが持ち上がる", NAMED, NAMED_SRC),
    P("endswith", 'if (endswith(s@name, "ft")) {\n    @P.y = 0.6;\n}', "name が ft で終わる左側だけが持ち上がる", NAMED, NAMED_SRC),
    P("tolower", 'string s = tolower((@P.x < 0) ? "A" : "B");\n@P.y = (s == "b") ? 0.6 : 0.2;', "大文字を小文字にしてから比べるので、右側が高くなる"),
    P("toupper", 'string s = toupper((@P.x < 0) ? "a" : "b");\n@P.y = (s == "B") ? 0.6 : 0.2;', "小文字を大文字にしてから比べるので、右側が高くなる"),
    P("re_find", 'if (re_find("piece[02]", s@name)) {\n    @P.y = 0.6;\n}', "正規表現に合う piece0 と piece2 だけが持ち上がり、真ん中は平らのまま", PIECES, PIECES_SRC),
    P("re_match", 'if (re_match("piece1", s@name)) {\n    @P.y = 0.6;\n}', "全体が一致する piece1（真ん中）だけが持ち上がる", PIECES, PIECES_SRC),
    P("re_replace", 'string number = re_replace("piece", "", s@name);\n@P.y = atoi(number) * 0.35;', "piece を消して残った番号が、段の高さになる", PIECES, PIECES_SRC),
    P("re_split", 'string s = (@P.x < 0) ? "a1b" : "a1b2c3d";\nstring words[] = re_split("[0-9]", s);\n@P.y = len(words) * 0.2;', "数字で区切った数が高さになる（左は 2、右は 4）"),
    # --- 数値の点検・計算 ---
    P("isfinite", "float big = pow(10.0, @P.x * 30.0);\nv@Cd = isfinite(big) ? {0.7, 0.7, 0.7} : {1.0, 0.2, 0.1};", "計算があふれて無限大になった右側だけが赤くなる"),
    P("isnan", 'string s = (@P.x < 0) ? "nan" : "1";\nfloat value = atof(s);\nv@Cd = isnan(value) ? {1.0, 0.2, 0.1} : {0.7, 0.7, 0.7};', "文字 nan を数に変えた左側は「数でない値」になり、赤くなる"),
    P("avg", "@P.y = avg(sin(@P.x * 3.0), sin(@P.z * 3.0)) * 0.6;", "2 方向の波を平均した、格子状の起伏になる"),
    P("sum", "@P.y = sum(abs(@P)) * 0.3;", "x・y・z の大きさの合計が高さになり、ひし形の谷になる"),
    # --- 行列・回転・色 ---
    P("ident", "matrix3 m = ident();\nm.xx = 1.6;\nm.yy = 0.4;\n@P *= m;", "単位行列の値を変えて掛けるので、球が横に伸びて縦につぶれる", SPHERE),
    P("matrix", "matrix m = matrix(1.0);\nm.wy = 0.8;\n@P *= m;", "移動の成分を書き換えた行列を掛けるので、球が 0.8 上がる", SPHERE),
    P("transpose", "matrix3 m = ident();\nrotate(m, radians(40), {0, 0, 1});\nm = transpose(m);\n@P *= m;", "回転の行列を入れ替える（転置する）と、逆向きに 40 度回る", BOX_FLAT),
    P("outerproduct", "vector d = normalize({1, 1, 0});\nmatrix3 m = outerproduct(d, d);\n@P = lerp(@P, @P * m, 0.8);", "球が、斜め 45 度の向きに細長くなる（向き d への投影を 8 割混ぜた）", SPHERE),
    P("ptransform", "matrix m = maketransform(0, 0, {0, 0.6, 0}, {0, 30, 0});\n@P = ptransform(@P, m);", "箱が、30 度回って 0.6 上がる（位置には移動もかかる）", BOX_FLAT),
    P("vtransform", "matrix m = maketransform(0, 0, {0, 5, 0}, {0, 0, 90});\n@P += vtransform({0.8, 0.0, 0.0}, m);", "向き（右）に回転だけがかかって上向きになり、球が 0.8 上がる（移動の 5 は無視される）", SPHERE),
    P("ntransform", "matrix m = maketransform(0, 0, {0, 0, 0}, {0, 0, 90});\nv@Cd = abs(ntransform(@N, m));", "法線を 90 度回した向きが色になる（赤と緑の位置が入れ替わる）", SPHERE),
    P("cracktransform", "matrix m = maketransform(0, 0, {0, 0, 0}, {0, 0, 30});\nvector r = cracktransform(0, 0, 1, {0, 0, 0}, m);\n@P = qrotate(quaternion(radians(r.z), {0, 0, 1}), @P);", "行列から取り出した回転（30 度）で、箱が傾く", BOX_FLAT),
    P("qconvert", "vector4 q = quaternion(radians(45), {0, 0, 1});\nmatrix3 m = qconvert(q);\n@P *= m;", "回転を表す値を行列に直して掛けるので、箱が 45 度回る", BOX_FLAT),
    P("quaterniontoeuler", "vector4 q = quaternion(radians(45), {0, 0, 1});\nvector angles = quaterniontoeuler(q, 0);\n@P.y = angles.z * smooth(-2.0, 2.0, @P.x);", "取り出した角度（45 度 = 約 0.79 ラジアン）が、右端の高さになる"),
    P("ctransform", 'v@Cd = ctransform("hsv", "rgb", set(fit(@P.x, -2.0, 2.0, 0.0, 1.0), 1.0, 1.0));', "色相の値を RGB に直すので、左から右へ虹色になる"),
]

# 画面が変わらない関数は、撮らずに、コードだけを載せる: {キー: (実例, 見るところ)}
VEX_TEXT_ONLY: dict[str, tuple[str, str]] = {
    "vex/printf": (
        'Attribute Wrangle ノードを置き、Run Over を Points（初期値）にして、VEXpression に次の式を書きます: if (@ptnum < 3) { printf("point %d height %g\\n", @ptnum, @P.y); }　入力は、板（Grid）です。',
        "形は変わりません。コンソール（またはノードの情報）に、点 0〜2 の番号と高さが出ます。"),
}

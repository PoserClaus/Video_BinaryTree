"""
Binary Search Tree Animation – Zahlenratespiel 1–100
=====================================================
Ausführen mit:
    manim -pql binary_search_animation.py BinarySearchScene
    manim -pqh binary_search_animation.py BinarySearchScene
"""

from manim import *

# ─────────────────────────────────────────────────────────────────────────────
# Farben
# ─────────────────────────────────────────────────────────────────────────────
BG           = "#080b14"
NODE_FILL    = "#12182e"
ACTIVE_FILL  = "#f5c018"
ACTIVE_STR   = "#ffe680"
FOUND_FILL   = "#00e87a"
FOUND_STR    = "#afffcf"
ELIM_FILL    = "#0a0d1a"
ELIM_STR     = "#151a30"
ELIM_OPACITY = 0.15

LEVEL_COLORS = [
    "#ffe44d",  # depth 0 → +5
    "#ffb347",  # depth 1 → +4
    "#ff7f3f",  # depth 2 → +3
    "#e8503a",  # depth 3 → +2
    "#c03060",  # depth 4 → +1
    "#707080",  # depth 5 →  0
    "#ff4444",  # depth 6 → −1
]
REWARDS    = [5, 4, 3, 2, 1, 0, -1]
NODE_RADII = [0.28, 0.22, 0.17, 0.13, 0.11, 0.09, 0.08]  # etwas kleiner
FONT_SIZES = [18,   15,   12,   10,    8,    7,    6  ]


# ─────────────────────────────────────────────────────────────────────────────
# Baum-Hilfsfunktionen
# ─────────────────────────────────────────────────────────────────────────────
def build_tree(lo=1, hi=100, depth=0):
    if lo > hi:
        return None
    mid = (lo + hi) // 2
    return {"val": mid, "depth": depth, "lo": lo, "hi": hi,
            "left": build_tree(lo, mid - 1, depth + 1),
            "right": build_tree(mid + 1, hi, depth + 1)}


def assign_positions(node, x=0.0, y=0.0, dx=7.0, dy=1.15, result=None):
    if result is None:
        result = {}
    if node is None:
        return result
    result[node["val"]] = {"pos": np.array([x, y, 0]),
                           "depth": node["depth"],
                           "lo": node["lo"], "hi": node["hi"]}
    assign_positions(node["left"],  x - dx, y - dy, dx / 2, dy, result)
    assign_positions(node["right"], x + dx, y - dy, dx / 2, dy, result)
    return result


def collect_edges(node, result=None):
    if result is None:
        result = []
    if node is None:
        return result
    if node["left"]:
        result.append((node["val"], node["left"]["val"]))
        collect_edges(node["left"], result)
    if node["right"]:
        result.append((node["val"], node["right"]["val"]))
        collect_edges(node["right"], result)
    return result


def binary_search_path(target, lo=1, hi=100):
    path = []
    while lo <= hi:
        mid = (lo + hi) // 2
        path.append((mid, lo, hi))
        if mid == target:
            break
        elif mid < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return path


# ─────────────────────────────────────────────────────────────────────────────
# Szene
# ─────────────────────────────────────────────────────────────────────────────
class BinarySearchScene(MovingCameraScene):

    TARGET = 73

    def construct(self):
        self.camera.background_color = BG

        # ── Baum aufbauen ─────────────────────────────────────────────────────
        root  = build_tree()
        pmap  = assign_positions(root, x=0, y=0.0, dx=7.0, dy=1.15)
        edges = collect_edges(root)
        path  = binary_search_path(self.TARGET)

        all_x = [info["pos"][0] for info in pmap.values()]
        all_y = [info["pos"][1] for info in pmap.values()]
        tree_left  = min(all_x)   # ≈ −13.6
        tree_right = max(all_x)   # ≈  13.8
        tree_top   = max(all_y)   # =   0.0  (Wurzel)
        tree_bot   = min(all_y)   # ≈  −6.9

        # ── Skala-Position: klar LINKS vom Baum ──────────────────────────────
        # Mitte der Skala-Gruppe: 3.0 Einheiten links vom linken Baumrand
        SCALE_GAP   = 3.0          # Abstand Skala-Mitte ↔ linker Baumrand
        label_cx    = tree_left - SCALE_GAP   # ≈ −16.6

        # ── Titel-Position: deutlich ÜBER der Wurzel ──────────────────────────
        TITLE_ABOVE = 1.6          # Einheiten über Wurzel (y=0)
        title_y     = tree_top + TITLE_ABOVE   # ≈ 1.6

        # ── Kamera-Frame so setzen, dass Skala + Titel + Baum + Rand passen ──
        content_left   = label_cx - 1.2      # Skala braucht ca. 1.2 links
        content_right  = tree_right + 0.5
        content_top    = title_y + 0.5
        content_bottom = tree_bot - 0.5

        content_w = content_right - content_left
        content_h = content_top   - content_bottom
        final_w   = max(content_w, content_h * 16 / 9)
        final_h   = final_w / (16 / 9)

        cx = (content_left + content_right) / 2
        cy = (content_top  + content_bottom) / 2

        self.camera.frame.set_width(final_w)
        self.camera.frame.move_to([cx, cy, 0])

        scale = final_w / 14.2

        # ── Titel ─────────────────────────────────────────────────────────────
        title = Text(
            f"Binary Search  ·  Target = {self.TARGET}",
            font_size=int(20 * scale),
            color="#7788bb", font="Courier New",
        ).move_to([cx, title_y, 0])

        # ── Level-Skala links (bar + reward-text) ─────────────────────────────
        # Wir ordnen die Bars anhand der echten Y-Koordinaten der Ebenen
        depth_to_y = {}
        for info in pmap.values():
            d = info["depth"]
            if d not in depth_to_y:
                depth_to_y[d] = info["pos"][1]

        bar_w   = 0.12 * scale
        bar_h   = 0.38 * scale
        txt_off = 0.55 * scale   # Abstand Text rechts vom Bar-Mittelpunkt

        level_group = VGroup()
        for depth in sorted(depth_to_y):
            reward = REWARDS[min(depth, 6)]
            color  = LEVEL_COLORS[min(depth, 6)]
            y      = depth_to_y[depth]
            r_str  = f"+{reward}" if reward > 0 else str(reward)

            bar = Rectangle(
                width=bar_w, height=bar_h,
                fill_color=color, fill_opacity=1.0, stroke_width=0,
            ).move_to([label_cx - txt_off / 2, y, 0])

            lbl = Text(r_str,
                       font_size=int(20 * scale),
                       color=color, font="Courier New", weight=BOLD,
                       ).move_to([label_cx + txt_off / 2, y, 0])

            level_group.add(bar, lbl)

        # ── Kanten ────────────────────────────────────────────────────────────
        edge_mobs = {}
        for parent, child in edges:
            depth = pmap[child]["depth"]
            col   = LEVEL_COLORS[min(depth, 6)]
            line  = Line(pmap[parent]["pos"], pmap[child]["pos"],
                         stroke_width=max(0.4, 1.2 * scale),
                         stroke_color=col, stroke_opacity=0.38)
            edge_mobs[(parent, child)] = line

        # ── Knoten ────────────────────────────────────────────────────────────
        node_circles = {}
        node_labels  = {}
        node_orig_color = {}

        for val, info in pmap.items():
            depth = info["depth"]
            r     = NODE_RADII[min(depth, 6)] * scale
            col   = LEVEL_COLORS[min(depth, 6)]
            fs    = max(4, int(FONT_SIZES[min(depth, 6)] * scale))

            circ = Circle(radius=r, fill_color=NODE_FILL, fill_opacity=1,
                          stroke_color=col,
                          stroke_width=max(0.5, 1.3 * scale)).move_to(info["pos"])
            lbl  = Text(str(val), font_size=fs, color=col,
                        font="Courier New", weight=BOLD).move_to(info["pos"])

            node_circles[val]    = circ
            node_labels[val]     = lbl
            node_orig_color[val] = col

        # ── Einblenden ────────────────────────────────────────────────────────
        self.play(FadeIn(title, shift=DOWN * 0.08 * scale), run_time=0.5)
        self.play(FadeIn(level_group, shift=RIGHT * 0.1 * scale), run_time=0.5)
        self.play(
            LaggedStart(*[Create(e) for e in edge_mobs.values()],
                        lag_ratio=0.003, run_time=1.8)
        )
        self.play(
            LaggedStart(
                *[AnimationGroup(GrowFromCenter(node_circles[v]),
                                 FadeIn(node_labels[v])) for v in pmap],
                lag_ratio=0.004, run_time=2.0,
            )
        )
        self.wait(0.5)

        # ── Suche animieren ───────────────────────────────────────────────────
        eliminated = set()
        lo_cur, hi_cur = 1, 100

        for step_idx, (guessed, lo_before, hi_before) in enumerate(path):
            depth   = pmap[guessed]["depth"]
            reward  = REWARDS[min(depth, 6)]
            is_last = (guessed == self.TARGET)
            r_col   = FOUND_FILL if reward > 0 else ("#ff5555" if reward < 0 else "#aaaaaa")

            # Knoten aufleuchten
            fill   = FOUND_FILL if is_last else ACTIVE_FILL
            stroke = FOUND_STR  if is_last else ACTIVE_STR
            self.play(
                node_circles[guessed].animate
                    .set_fill(fill).set_stroke(stroke, width=max(1.5, 2.2 * scale)),
                node_labels[guessed].animate.set_color(BG),
                run_time=0.3,
            )

            # Level-Bar in der Skala aufleuchten + gestrichelte Verbindungslinie
            bar_idx = depth * 2
            lbl_idx = depth * 2 + 1
            bar_mob = level_group[bar_idx]
            lbl_mob = level_group[lbl_idx]

            connector = DashedLine(
                bar_mob.get_right(),
                node_circles[guessed].get_left(),
                dash_length=0.15 * scale,
                stroke_width=max(0.8, 1.1 * scale),
                stroke_color=r_col,
                stroke_opacity=0.55,
            )

            self.play(
                bar_mob.animate.set_fill(r_col).scale(1.7),
                lbl_mob.animate.set_color(WHITE).scale(1.5),
                Create(connector),
                run_time=0.25,
            )
            self.wait(0.45)
            self.play(
                bar_mob.animate.set_fill(LEVEL_COLORS[min(depth, 6)]).scale(1 / 1.7),
                lbl_mob.animate.set_color(LEVEL_COLORS[min(depth, 6)]).scale(1 / 1.5),
                FadeOut(connector),
                run_time=0.22,
            )

            if is_last:
                r_node = NODE_RADII[min(depth, 6)] * scale
                pulse  = Circle(radius=r_node * 1.1, color=FOUND_FILL,
                                stroke_width=max(1, 2 * scale),
                                fill_opacity=0).move_to(pmap[guessed]["pos"])
                self.play(pulse.animate.scale(4.0).set_opacity(0), run_time=0.7)
                self.remove(pulse)
                break

            # Intervall einschränken
            new_lo = guessed + 1 if self.TARGET > guessed else lo_cur
            new_hi = hi_cur       if self.TARGET > guessed else guessed - 1

            to_elim = {v for v in pmap
                       if not (new_lo <= v <= new_hi) and v not in eliminated}
            if to_elim:
                self.play(
                    LaggedStart(
                        *[AnimationGroup(
                            node_circles[v].animate
                                .set_fill(ELIM_FILL)
                                .set_stroke(ELIM_STR, width=0.3)
                                .set_opacity(ELIM_OPACITY),
                            node_labels[v].animate.set_opacity(ELIM_OPACITY * 0.5),
                          ) for v in to_elim],
                        lag_ratio=0.002, run_time=0.45,
                    )
                )
                eliminated |= to_elim

            lo_cur, hi_cur = new_lo, new_hi

        self.wait(1.5)

        # ── Baum restaurieren ─────────────────────────────────────────────────
        restore = []
        for v in eliminated | {self.TARGET}:
            col = node_orig_color[v]
            restore.append(
                node_circles[v].animate
                    .set_fill(NODE_FILL)
                    .set_stroke(col, width=max(0.5, 1.3 * scale))
                    .set_opacity(1)
            )
            restore.append(
                node_labels[v].animate.set_color(col).set_opacity(1)
            )

        self.play(*restore, run_time=1.0)
        self.wait(1.2)

class GameDescription(Scene):
    def construct(self):
        # --- 1. Introduction ---
        title = Text("The Rules", font_size=40, color=BLUE)
        self.play(Write(title))
        self.wait(4)
        self.play(title.animate.to_edge(UP))

        # --- 2. The Rules ---
        rules = VGroup(
            Tex(r"1. Player A picks a number: $x_{target} \in \{1,2,\dots,100\}$"),
            Tex(r"2. Player B takes a guess $a_{i}$ where $i$ is the attempt"),
            Tex(r"3. Playber B gets told if: $$a_{i} > x_{target}$$ $$a_{i} = x_{target}$$ $$a_{i} < x_{target}$$")
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.5)

        rules.scale(0.6)

        for rule in rules:
            self.play(FadeIn(rule, shift=RIGHT))
            self.wait(5)

        self.play(rules.animate.shift(LEFT * 3))

        # --- 3. The Reward System (Table) ---
        # Define the data for the table
        table_data = [
            ["1", "+5"],
            ["2", "+4"],
            ["3", "+3"],
            ["4", "+2"],
            ["5", "+1"],
            ["6", "0"],
            ["7", "-1"],
            ["8", "-2"]
        ]
        
        reward_table = Table(
            table_data,
            col_labels=[Text("Attempt"), Text("Reward")],
            include_outer_lines=True,

        ).scale(0.3).next_to(rules, RIGHT, buff=1)

        # Color coding the rewards
        # Rows are index 1 to 7 (after header)
        reward_table.get_entries((2,2)).set_color(GREEN) 
        reward_table.get_entries((3,2)).set_color(GREEN) 
        reward_table.get_entries((4,2)).set_color(GREEN) 
        reward_table.get_entries((5,2)).set_color(GREEN) 
        reward_table.get_entries((6,2)).set_color(GREEN) 
        reward_table.get_entries((8,2)).set_color(RED) 
        reward_table.get_entries((9,2)).set_color(RED)    

        table_title = Text("Reward System", font_size=30).next_to(reward_table, UP)

        self.play(Create(reward_table), Write(table_title))
        self.wait(5)

class WhatToProve(Scene):
    def construct(self):
        # --- 1. Introduction ---
        title = Text("What we will show", font_size=40, color=BLUE)
        self.play(Write(title))
        self.wait(4)
        self.play(title.animate.to_edge(UP))

        proves = VGroup(
            Tex(r"1. The Nash equilibrium for Player B is $\ge 0$, even if Player A chooses from $x_{target} \in \{1,2,\dots,102\}$"),
            Tex(r"2. The Nash equilibrium for Player B is $>$ 0, if Player A chooses from $x_{target} \in \{1,2,\dots,100\}$"),
            Tex(r"3. 'In game theory, a Nash equilibrium is a situation where no player could gain more by changing their own strategy (holding all other players' strategies fixed) in a game.'"),
            Tex(r"4. Claim: Player B should always play the game (with the right strategy) regardless of strategy changes from Player A"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.5)
        
        proves.scale(0.7)
        for prove in proves:
            self.play(FadeIn(prove, shift=RIGHT))
            self.wait(5)

        self.play(proves.animate.shift(LEFT * 3))

class DidNotWork(Scene):
    pass

class Solution(Scene):
    def construct(self):
        # 1. SETTINGS & COLORS
        COLOR_NORMAL = BLUE
        COLOR_CHANGE = RED
        NODE_RADIUS = 0.35  # Slightly smaller to ensure everything fits
        y_map = {2: 2.5, 1: 0.8, 0: -1, -1: -2.8} # Adjusted vertical spacing

        # 2. LEVEL MARKERS
        levels = VGroup(*[
            Text(str(i)).move_to([-5.5, y_map[i], 0]).scale(0.7)
            for i in [2, 1, 0, -1]
        ])

        # 3. BASE LAYOUT (Original Tree)
        layout = {
            "5/6": [0, y_map[2], 0],
            "2/3": [-1.8, y_map[1], 0], 
            "8/9": [1.8, y_map[1], 0],
            "1":   [-3.0, y_map[0], 0],
            "4":   [-0.6, y_map[0], 0],
            "7":   [0.6, y_map[0], 0],
            "10":  [3.0, y_map[0], 0],
        }

        edges = [
            ("5/6", "2/3"), ("5/6", "8/9"),
            ("2/3", "1"), ("2/3", "4"),
            ("8/9", "7"), ("8/9", "10")
        ]

        graph = Graph(
            list(layout.keys()), edges,
            layout=layout,
            labels=False, 
            vertex_config={"radius": NODE_RADIUS, "color": COLOR_NORMAL, "fill_opacity": 1}
        )

        # Labels with high z-index
        labels = {}
        for name, pos in layout.items():
            labels[name] = MathTex(name).move_to(pos).scale(0.9).set_z_index(100)
        
        current_label = labels["2/3"]
        other_labels = VGroup(*[labels[k] for k in labels if k != "2/3"])

        # --- ANIMATION SEQUENCE ---

        self.add(levels)
        self.play(Create(graph), Write(other_labels), Write(current_label))
        self.wait(2)

        # STEP 2: Transform 2/3 -> 2 and add 3 below
        new_label_2 = MathTex("2").move_to(layout["2/3"]).set_color(WHITE).scale(0.9).set_z_index(101)
        
        # Explicitly set radius=NODE_RADIUS to match the graph
        node_3 = LabeledDot(MathTex("3"), color=COLOR_CHANGE, radius=NODE_RADIUS).move_to([-1.2, y_map[-1], 0]).set_z_index(50)
        edge_4_3 = Line(graph.vertices["4"].get_center(), node_3.get_center(), color=COLOR_CHANGE).set_z_index(-1)

        self.play(
            graph.vertices["2/3"].animate.set_color(COLOR_CHANGE),
            FadeOut(current_label),
            FadeIn(new_label_2),
            FadeIn(node_3), Create(edge_4_3)
        )
        current_label = new_label_2 
        self.wait(2)

        # STEP 3: Change "2" -> "3" and add "2" below
        new_label_3 = MathTex("3").move_to(layout["2/3"]).set_color(WHITE).scale(0.9).set_z_index(101)
        
        # Explicitly set radius=NODE_RADIUS to match the graph
        node_2_bottom = LabeledDot(MathTex("2"), color=COLOR_CHANGE, radius=NODE_RADIUS).move_to([-2.4, y_map[-1], 0]).set_z_index(50)
        edge_1_2 = Line(graph.vertices["1"].get_center(), node_2_bottom.get_center(), color=COLOR_CHANGE).set_z_index(-1)

        self.play(
            FadeOut(node_3), FadeOut(edge_4_3),
            FadeOut(current_label),
            FadeIn(new_label_3),
            FadeIn(node_2_bottom), Create(edge_1_2)
        )
        current_label = new_label_3
        self.wait(2)

        # STEP 4: Return to Original
        final_label_23 = MathTex("2/3").move_to(layout["2/3"]).set_color(WHITE).scale(0.9).set_z_index(101)

        self.play(
            FadeOut(node_2_bottom), FadeOut(edge_1_2),
            FadeOut(current_label),
            FadeIn(final_label_23),
            graph.vertices["2/3"].animate.set_color(COLOR_NORMAL)
        )
        self.wait(3)

class BinarySearchTree(Scene):
    def construct(self):
        # 1. Daten definieren
        vertices = [8, 4, 12, 2, 6, 10, 14]
        edges = [(8, 4), (8, 12), (4, 2), (4, 6), (12, 10), (12, 14)]

        # 2. Graph erstellen 
        # Da LaTeX jetzt geht, nutzen wir wieder MathTex für die Labels
        bst = Graph(
            vertices, 
            edges, 
            layout="tree", 
            root_vertex=8,
            # Hier war der Fehler: In neueren Versionen nutzen wir oft 
            # 'vertex_spacing' (Tupel) oder lassen es für Standard-Trees weg
            layout_config={"vertex_spacing": (2, 1.5)}, 
            vertex_config={v: {"fill_color": BLUE} for v in vertices},
            labels=True # Nutzt jetzt automatisch MathTex
        )

        # 3. Titel
        title = MathTex(r"\text{Binary Search: Finding } 10", font_size=40).to_edge(UP)

        self.play(Write(title))
        self.play(Create(bst))
        self.wait(1)

        # 4. Such-Logik animieren
        search_path = [8, 12, 10]
        
        for i in range(len(search_path)):
            current_node = search_path[i]
            
            # Aktuellen Knoten gelb markieren
            self.play(bst[current_node].animate.set_color(YELLOW), run_time=0.6)
            
            if current_node == 10:
                self.play(Indicate(bst[current_node], color=GREEN))
                found = MathTex(r"10 = 10 \checkmark", color=GREEN).next_to(bst[current_node], RIGHT)
                self.play(Write(found))
            else:
                # Logik-Text anzeigen
                logic_str = r"10 > " + str(current_node) + r" \rightarrow \text{Rechts}" if current_node < 10 else r"10 < " + str(current_node) + r" \rightarrow \text{Links}"
                comment = MathTex(logic_str, font_size=30).to_edge(DOWN)
                self.play(Write(comment))
                self.wait(0.5)
                self.play(FadeOut(comment))
                
                # Bonus: Den falschen Teil des Baums ausblenden
                # (Hier könnte man noch bst.edges filtern, für den Anfang lassen wir es simpel)

        self.wait(2)


class ExpectedValueMath(Scene):
    def construct(self):
        # 1. The Formula
        formula = MathTex(
            r"E[R] = \frac{1}{n} \sum_{i=1}^{n} \text{Reward}(\text{guesses}_i)",
            font_size=42
        ).to_edge(UP)
        
        self.play(Write(formula))
        self.wait(1)

        # 2. The Breakdown Table
        # Let's show how many numbers land in which reward tier
        header = ["Guesses", "Count", "Reward"]
        rows = [
            ["1", "1", "+5"],
            ["2", "2", "+4"],
            ["3", "4", "+3"],
            ["4", "8", "+2"],
            ["5", "16", "+1"],
            ["6", "32", "0"],
            ["7", "37", "-1"]
        ]
        
        table = Table(
            rows,
            col_labels=[Text(h, font_size=24) for h in header],
            include_outer_lines=True
        ).scale(0.4).next_to(formula, DOWN, buff=0.5)

        self.play(Create(table))
        self.wait(2)

        # 3. The Calculation
        calc = MathTex(
            r"E[R] = \frac{(1 \cdot 5) + (2 \cdot 4) + (4 \cdot 3) + (8 \cdot 2) + (16 \cdot 1) + (32 \cdot 0) + (37 \cdot -1)}{100}",
            font_size=28
        ).shift(DOWN * 2)

        self.play(Write(calc))
        self.wait(2)

        # 4. Final Result
        # (5+8+12+16+16+0-37) = 20
        result = MathTex(
            r"E[R] = \frac{20}{100} = 0.20",
            color=YELLOW,
            font_size=48
        ).move_to(calc)

        self.play(Transform(calc, result))
        self.play(Indicate(result))
        
        summary = Text("On average, you win 0.20 per game.", font_size=32).next_to(result, DOWN)
        self.play(Write(summary))
        self.wait(3)
"""Small ManimGL smoke-test scene; optional inserts for Remotion shorts."""
from manimlib import *


class PhysicsDemo(Scene):
    def construct(self):
        title = Text("FORCE & MOTION", font_size=42)
        title.to_edge(UP)
        ball = Circle(radius=0.55, color=BLUE, fill_opacity=1)
        ball.shift(LEFT * 2)
        target = Circle(radius=0.55, color=GREEN, fill_opacity=0.35)
        target.shift(RIGHT * 2)
        arrow = Arrow(LEFT * 1.2, RIGHT * 1.2, color=YELLOW, buff=0)
        self.play(Write(title))
        self.play(Create(ball), Create(target))
        self.play(GrowArrow(arrow))
        self.play(ball.animate.move_to(target.get_center()), run_time=1.6)
        self.play(Indicate(target, color=GREEN))
        self.wait(0.4)

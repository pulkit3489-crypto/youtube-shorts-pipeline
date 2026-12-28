from manim import *

# Portrait composition for vertical Shorts. This is a clean explanatory insert,
# not a replacement for the Kiggy character or story environment.
config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9
config.frame_height = 16
config.frame_rate = 30
config.background_color = "#101827"


class PhysicsInsert(Scene):
    def construct(self):
        title = Text("FORCE → MOTION", font_size=52, weight=BOLD, color=WHITE)
        title.to_edge(UP, buff=1.1)

        track = Line(LEFT * 3.1, RIGHT * 3.1, color=GREY_B, stroke_width=12)
        track.shift(DOWN * 1.4)

        block = RoundedRectangle(
            width=1.15, height=1.15, corner_radius=0.16,
            fill_color="#35C78A", fill_opacity=1,
            stroke_color=WHITE, stroke_width=3,
        ).move_to(track.get_start() + UP * 0.68)

        force = Arrow(
            block.get_right(), block.get_right() + RIGHT * 1.5,
            buff=0.08, color="#FFC857", stroke_width=9,
            max_tip_length_to_length_ratio=0.22,
        )
        force_label = Text("PUSH", font_size=34, color="#FFC857", weight=BOLD)
        force_label.next_to(force, UP, buff=0.18)

        speed_label = Text("SPEED INCREASES", font_size=38, color=WHITE, weight=BOLD)
        speed_label.next_to(track, DOWN, buff=1.0)

        self.play(FadeIn(title, shift=DOWN * 0.25), Create(track), run_time=0.8)
        self.play(FadeIn(block, scale=0.8), GrowArrow(force), FadeIn(force_label), run_time=0.7)
        self.play(block.animate.shift(RIGHT * 2.1), force.animate.shift(RIGHT * 2.1),
                  force_label.animate.shift(RIGHT * 2.1), run_time=1.4, rate_func=linear)
        self.play(FadeIn(speed_label, shift=UP * 0.2), run_time=0.5)
        self.wait(0.6)

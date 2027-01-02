from manimlib import *

# Portrait composition for vertical Shorts. This is an optional explanatory
# insert, not a replacement for the Kiggy character or story environment.
config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9
config.frame_height = 16
config.frame_rate = 30
config.background_color = "#101827"


class PhysicsInsert(Scene):
    def construct(self):
        title = Text("FORCE -> MOTION", font_size=0.55, color=WHITE)
        title.to_edge(UP, buff=1.1)

        track = Line(LEFT * 3.1, RIGHT * 3.1, color=GREY_B, stroke_width=12)
        track.shift(DOWN * 1.4)

        block = Square(
            side_length=1.1,
            color="#35C78A",
            fill_color="#35C78A",
            fill_opacity=1,
        )
        block.move_to(track.get_start() + UP * 0.68)

        force = Arrow(
            block.get_right(), block.get_right() + RIGHT * 1.5,
            buff=0.08, color="#FFC857", stroke_width=9,
        )
        force_label = Text("PUSH", font_size=0.38, color="#FFC857")
        force_label.next_to(force, UP, buff=0.18)

        speed_label = Text("SPEED INCREASES", font_size=0.42, color=WHITE)
        speed_label.next_to(track, DOWN, buff=1.0)

        self.play(Write(title), ShowCreation(track), run_time=0.8)
        self.play(FadeIn(block), GrowArrow(force), FadeIn(force_label), run_time=0.7)
        self.play(
            ApplyMethod(block.shift, RIGHT * 2.1),
            ApplyMethod(force.shift, RIGHT * 2.1),
            ApplyMethod(force_label.shift, RIGHT * 2.1),
            run_time=1.4,
        )
        self.play(FadeIn(speed_label), run_time=0.5)
        self.wait(0.6)

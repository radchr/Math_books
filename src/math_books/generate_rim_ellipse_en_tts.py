"""English Narration: Steph Curry's Secret Math Cheat Code — Why a 30° Swish Is Impossible."""

from __future__ import annotations

from math_books.tts_engine import generate_topic_tts

SCENES = [
    {
        "id": "01_hook",
        "text": (
            "Think a basketball hoop is huge? Wrong! "
            "From above, the rim is eighteen inches wide — nearly twice the width of the basketball. "
            "Yet shoot too flat, and a clean swish becomes mathematically impossible!"
        ),
    },
    {
        "id": "02_perspective",
        "text": (
            "It is all about the ball's point of view. "
            "From above, the rim is a perfect circle, but from the side it squeezes into a narrow ellipse. "
            "The flatter your shot, the smaller that target shrinks — following the entry angle formula."
        ),
    },
    {
        "id": "03_flat_trap",
        "text": (
            "Drop your entry angle to thirty degrees. "
            "At that flat angle, your hoop collapses to exactly half its width — "
            "from eighteen inches down to nine inches wide. "
            "That is narrower than the basketball itself — a clean swish is forbidden by math!"
        ),
    },
    {
        "id": "04_curry_arc",
        "text": (
            "Now try Steph Curry's cheat code: lift your entry angle from thirty five to fifty degrees. "
            "Your margin for error explodes almost five times wider! "
            "Why not shoot even higher? A steeper arc stays in the air longer, so tiny hand errors grow."
        ),
    },
    {
        "id": "05_challenge",
        "text": (
            "Quick challenge for you! "
            "What is the smallest entry angle where a basketball can first swish cleanly without touching the rim? "
            "Pause! Answer: about thirty two degrees. "
            "Remember, this is a clean swish model without bounces, so test a higher rainbow arc at practice!"
        ),
    },
]


def main() -> None:
    generate_topic_tts(SCENES, "videos/video_rim_ellipse_en", language="en")


if __name__ == "__main__":
    main()

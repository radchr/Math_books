"""English Narration: Tim Duncan's Secret Backboard Portal — Mirror-Rim Bank Shot Geometry."""

from __future__ import annotations

from math_books.tts_engine import generate_topic_tts

SCENES = [
    {
        "id": "01_hook",
        "text": (
            "Tim Duncan banked shots in with his eyes closed! "
            "That white square on the backboard is not decoration — it is a hidden geometry portal. "
            "So why does it work like magic from the wing, yet fail completely from the corner?"
        ),
    },
    {
        "id": "02_mirror_rim",
        "text": (
            "Imagine the glass backboard is a giant mirror. "
            "The center of the rim sits fifteen inches in front of the glass. "
            "Reflect that rim fifteen inches behind the backboard. "
            "Draw a straight line from your hands to the mirror rim — it marks your exact target on the glass!"
        ),
    },
    {
        "id": "03_angle_45",
        "text": (
            "From the wing at forty five degrees, the angle in equals the angle out, "
            "so the ball drops straight into the hoop. "
            "But on the baseline at zero degrees, you stand almost in the plane of the glass — "
            "any bounce skims right past the rim!"
        ),
    },
    {
        "id": "04_real_game",
        "text": (
            "Look at the backboard from the front: on a wing bank shot, aim for the upper corner of the box, "
            "not the middle. "
            "Remember, this is a simple no-spin model. "
            "In real games, backspin slows the rebound and softly drops the ball straight through the net."
        ),
    },
    {
        "id": "05_challenge",
        "text": (
            "Quick challenge for you! "
            "If you stand dead center straight in front of the hoop, where should you aim on the glass? "
            "Pause! Answer: right in the middle of the square, directly above the rim — "
            "at ninety degrees, the ball bounces straight back in!"
        ),
    },
]


def main() -> None:
    generate_topic_tts(SCENES, "videos/video_bank_shot_en", language="en")


if __name__ == "__main__":
    main()

"""English Narration: Wembanyama's Ape Index & the Cube Law of Defense (+10% arms -> +33% 3D volume)."""

from __future__ import annotations

from math_books.tts_engine import generate_topic_tts

SCENES = [
    {
        "id": "01_hook",
        "text": (
            "The tallest star in basketball stands seven feet four inches tall, "
            "yet his wingspan stretches an unreal eight feet across! "
            "Adding ten percent to arm length sounds small. "
            "So why does it turn a defender into a monster?"
        ),
    },
    {
        "id": "02_square_law",
        "text": (
            "It comes down to the geometry of scaling. "
            "When you guard a passing lane, your flat reach forms a semicircle "
            "whose area grows with the square of your radius. "
            "Add ten percent to your reach, and your defensive shield jumps twenty one percent!"
        ),
    },
    {
        "id": "03_cube_law",
        "text": (
            "But basketball happens in three dimensions! "
            "Your zone above the floor forms a dome whose volume grows with the cube of your radius. "
            "Just ten percent longer arms give you thirty three percent more space!"
        ),
    },
    {
        "id": "04_home_test",
        "text": (
            "Remember the limit of this model: long arms never replace quick feet and sharp timing. "
            "Now test yourself like a pro scout: measure your height and fingertip wingspan at home. "
            "If your wingspan beats your height, you have a built in defensive edge!"
        ),
    },
    {
        "id": "05_challenge",
        "text": (
            "Quick challenge for you! "
            "If a defender has twenty percent longer reach, how much does their three dimensional reach volume grow? "
            "Pause! Answer: nearly seventy three percent — "
            "cubing that twenty percent turns a small edge into giant coverage!"
        ),
    },
]


def main() -> None:
    generate_topic_tts(SCENES, "videos/video_ape_index_en", language="en")


if __name__ == "__main__":
    main()

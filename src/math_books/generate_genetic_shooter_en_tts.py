"""English Narration: AI Learns Basketball From Scratch (500 vs 50,000 shots, genetic evolution)."""

from __future__ import annotations

from math_books.tts_engine import generate_topic_tts

SCENES = [
    {
        "id": "01_hook",
        "text": (
            "I gave an algorithm a basketball and zero knowledge of physics. "
            "In generation one, fifty clones shoot completely at random — into the floor, into the ceiling! "
            "Only the five closest to the rim survive. "
            "Can evolution invent a pro jump shot all by itself?"
        ),
    },
    {
        "id": "02_robot_500",
        "text": (
            "The winners pass on their angle and speed with tiny mutations. "
            "By shot five hundred, pure chaos hits the target — "
            "and the robot finds the fastest clean swish at forty two degrees! "
            "One hundred percent accuracy, if you are a machine."
        ),
    },
    {
        "id": "03_tremor_twist",
        "text": (
            "Now add human reality! Even a star shooter has tiny hand tremor: "
            "under one degree of angle error and half a percent of speed error. "
            "Turn that tremor on, and the robot's flat shot collapses! "
            "Clean swishes crash from one hundred down to fifteen percent — almost every ball clanks off the rim!"
        ),
    },
    {
        "id": "04_evolution_50k",
        "text": (
            "Next, we run fifty generations with twenty noisy throws per clone, "
            "keeping only clones that score with hand tremor. "
            "With zero coaching or equations, evolution lifts the arc on its own to fifty four degrees! "
            "Rim clearance widens, and clean shots jump nearly four times higher, up to fifty six percent! "
            "Our simple model ignores air drag and spin, yet the same math holds."
        ),
    },
    {
        "id": "05_challenge",
        "text": (
            "Quick check for you! Why did evolution stop lifting the arc before sixty four degrees? "
            "Pause! Answer: an overly steep arc magnifies tiny speed errors. "
            "And your brain at practice works just like evolution — every miss simply trims away a weaker shot!"
        ),
    },
]


def main() -> None:
    generate_topic_tts(SCENES, "videos/video_genetic_shooter_en", language="en")


if __name__ == "__main__":
    main()

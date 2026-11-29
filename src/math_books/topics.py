"""Topic metadata and content discovery, independent of synthesis and rendering."""

from __future__ import annotations

import dataclasses
import importlib
from pathlib import Path

from math_books.languages import validate_language
from math_books.lessons import discover_lessons, lesson_path, load_lesson


@dataclasses.dataclass(frozen=True)
class VideoTopic:
    key: str
    video_dir: str
    scene_file: str
    scene_class: str
    output_name: str
    tts_module: str
    language: str = "ru"
    lesson_file: str | None = None
    bg_music_track: str | None = None
    bg_music_gain_db: float = -16.0


TEST_VIDEOS_DIR = "test_videos"
PRODUCTION_VIDEOS_DIR = "videos"

VIDEO_TOPICS: dict[str, VideoTopic] = {
    "free_throws": VideoTopic(
        key="free_throws",
        video_dir="videos/video_free_throws",
        scene_file="src/math_books/free_throws_scene.py",
        scene_class="FreeThrowsBasketball",
        output_name="free_throws.mp4",
        tts_module="math_books.generate_free_throws_tts",
    ),
    "basketball": VideoTopic(
        key="basketball",
        video_dir="videos/video_basketball",
        scene_file="src/math_books/basketball_triangles_scene.py",
        scene_class="BasketballTriangles",
        output_name="basketball_triangles.mp4",
        tts_module="math_books.generate_tts",
    ),
    "ahrens": VideoTopic(
        key="ahrens",
        video_dir="videos/video_ahrens",
        scene_file="src/math_books/ahrens_basketball_scene.py",
        scene_class="AhrensBasketball",
        output_name="ahrens_basketball.mp4",
        tts_module="math_books.generate_ahrens_tts",
    ),
    "simpson": VideoTopic(
        key="simpson",
        video_dir="videos/video_simpson",
        scene_file="src/math_books/simpson_basketball_scene.py",
        scene_class="SimpsonBasketball",
        output_name="simpson_basketball.mp4",
        tts_module="math_books.generate_simpson_tts",
    ),
    "moneybart": VideoTopic(
        key="moneybart",
        video_dir="videos/video_moneybart",
        scene_file="src/math_books/moneybart_scene.py",
        scene_class="MoneyBartBasketball",
        output_name="moneybart_basketball.mp4",
        tts_module="math_books.generate_moneybart_tts",
    ),
    "hothand": VideoTopic(
        key="hothand",
        video_dir="videos/video_hothand",
        scene_file="src/math_books/hothand_scene.py",
        scene_class="HotHandBasketball",
        output_name="hothand_basketball.mp4",
        tts_module="math_books.generate_hothand_tts",
    ),
    "buzzer": VideoTopic(
        key="buzzer",
        video_dir="videos/video_buzzer",
        scene_file="src/math_books/buzzer_scene.py",
        scene_class="BuzzerBeaterBasketball",
        output_name="buzzer_basketball.mp4",
        tts_module="math_books.generate_buzzer_tts",
    ),
    "rim_ellipse": VideoTopic(
        key="rim_ellipse",
        video_dir="videos/video_rim_ellipse",
        scene_file="src/math_books/rim_ellipse_scene.py",
        scene_class="RimEllipseBasketball",
        output_name="rim_ellipse_basketball.mp4",
        tts_module="math_books.generate_rim_ellipse_tts",
    ),
    "jordan_hangtime": VideoTopic(
        key="jordan_hangtime",
        video_dir="videos/video_jordan_hangtime",
        scene_file="src/math_books/jordan_hangtime_scene.py",
        scene_class="JordanHangtimeBasketball",
        output_name="jordan_hangtime_basketball.mp4",
        tts_module="math_books.generate_jordan_hangtime_tts",
    ),
    "bank_shot": VideoTopic(
        key="bank_shot",
        video_dir="videos/video_bank_shot",
        scene_file="src/math_books/bank_shot_scene.py",
        scene_class="BankShotBasketball",
        output_name="bank_shot_basketball.mp4",
        tts_module="math_books.generate_bank_shot_tts",
    ),
    "voronoi_court": VideoTopic(
        key="voronoi_court",
        video_dir="videos/video_voronoi_court",
        scene_file="src/math_books/voronoi_court_scene.py",
        scene_class="VoronoiCourtBasketball",
        output_name="voronoi_court_basketball.mp4",
        tts_module="math_books.generate_voronoi_court_tts",
        bg_music_track="calm_science",
        bg_music_gain_db=-16.0,
    ),
    "corner_three": VideoTopic(
        key="corner_three",
        video_dir="videos/video_corner_three",
        scene_file="src/math_books/corner_three_scene.py",
        scene_class="CornerThreeBasketball",
        output_name="corner_three_basketball.mp4",
        tts_module="math_books.generate_corner_three_tts",
        bg_music_track="calm_science",
        bg_music_gain_db=-16.0,
    ),
    "rim_ellipse_en": VideoTopic(
        key="rim_ellipse_en",
        video_dir="videos/video_rim_ellipse_en",
        scene_file="src/math_books/rim_ellipse_en_scene.py",
        scene_class="RimEllipseEnBasketball",
        output_name="rim_ellipse_en_basketball.mp4",
        tts_module="math_books.generate_rim_ellipse_en_tts",
        language="en",
        bg_music_track="calm_science",
        bg_music_gain_db=-16.0,
    ),
    "bank_shot_en": VideoTopic(
        key="bank_shot_en",
        video_dir="videos/video_bank_shot_en",
        scene_file="src/math_books/bank_shot_en_scene.py",
        scene_class="BankShotEnBasketball",
        output_name="bank_shot_en_basketball.mp4",
        tts_module="math_books.generate_bank_shot_en_tts",
        language="en",
        bg_music_track="calm_science",
        bg_music_gain_db=-16.0,
    ),
    "ape_index": VideoTopic(
        key="ape_index",
        video_dir="videos/video_ape_index",
        scene_file="src/math_books/ape_index_scene.py",
        scene_class="ApeIndexBasketball",
        output_name="ape_index_basketball.mp4",
        tts_module="math_books.generate_ape_index_tts",
        bg_music_track="calm_science",
        bg_music_gain_db=-16.0,
    ),
    "ape_index_en": VideoTopic(
        key="ape_index_en",
        video_dir="videos/video_ape_index_en",
        scene_file="src/math_books/ape_index_en_scene.py",
        scene_class="ApeIndexEnBasketball",
        output_name="ape_index_en_basketball.mp4",
        tts_module="math_books.generate_ape_index_en_tts",
        language="en",
        bg_music_track="calm_science",
        bg_music_gain_db=-16.0,
    ),
    "genetic_shooter": VideoTopic(
        key="genetic_shooter",
        video_dir="videos/video_genetic_shooter",
        scene_file="src/math_books/genetic_shooter_scene.py",
        scene_class="GeneticShooterBasketball",
        output_name="genetic_shooter_basketball.mp4",
        tts_module="math_books.generate_genetic_shooter_tts",
        bg_music_track="calm_science",
        bg_music_gain_db=-16.0,
    ),
    "genetic_shooter_en": VideoTopic(
        key="genetic_shooter_en",
        video_dir="videos/video_genetic_shooter_en",
        scene_file="src/math_books/genetic_shooter_scene.py",
        scene_class="GeneticShooterEnBasketball",
        output_name="genetic_shooter_en_basketball.mp4",
        tts_module="math_books.generate_genetic_shooter_en_tts",
        language="en",
        bg_music_track="calm_science",
        bg_music_gain_db=-16.0,
    ),
}


def project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def get_topic(key: str, language: str = "ru", root: Path | None = None) -> VideoTopic:
    validate_language(language)
    base = root or project_root()
    if key in VIDEO_TOPICS:
        topic = VIDEO_TOPICS[key]
        if language != topic.language:
            raise ValueError(f"Legacy topic {key!r} has no {language} translation; create a new lesson")
        return topic
    path = lesson_path(base, key)
    if not path.is_file():
        raise ValueError(f"Unknown topic {key!r}; add content/lessons/{key}.json")
    rows = load_lesson(base, key, language)
    return VideoTopic(
        key,
        f"videos/video_{key}/{language}",
        "src/math_books/localized_lesson_scene.py",
        "LocalizedLessonScene",
        f"{key}.mp4",
        "",
        language,
        str(path.relative_to(base)),
        rows[0].get("bg_music_track"),
        rows[0].get("bg_music_gain_db", -26.0),
    )


def available_topics(root: Path, language: str = "ru") -> dict[str, VideoTopic]:
    validate_language(language)
    topics = {key: topic for key, topic in VIDEO_TOPICS.items() if topic.language == language}
    for key in discover_lessons(root):
        if key in VIDEO_TOPICS:
            raise ValueError(f"New lesson collides with legacy topic: {key}")
        topics[key] = get_topic(key, language, root)
    return topics


def topic_scenes(topic: VideoTopic, base: Path) -> list[dict]:
    if topic.lesson_file is not None:
        return load_lesson(base, topic.key, topic.language)
    return importlib.import_module(topic.tts_module).SCENES

"""Exact independent-shot scores for teaching risk without simulations."""

from fractions import Fraction
from math import comb


def score_distribution(attempts: int, points: int, probability: Fraction) -> dict[int, Fraction]:
    """Return every score and its binomial mass; inputs are stipulated, not NBA data."""
    if type(attempts) is not int or not 0 <= attempts <= 100:
        raise ValueError("attempts must be an integer between 0 and 100")
    if type(points) is not int or points < 1:
        raise ValueError("points must be a positive integer")
    if not isinstance(probability, Fraction) or not 0 <= probability <= 1:
        raise ValueError("probability must be an exact Fraction in [0, 1]")
    return {
        points * hits: comb(attempts, hits) * probability**hits * (1 - probability) ** (attempts - hits)
        for hits in range(attempts + 1)
    }


def win_probability(attempts: int, points: int, probability: Fraction, opponent_score: int) -> Fraction:
    """Count strict victories; a tie never counts as winning."""
    if type(opponent_score) is not int or opponent_score < 0:
        raise ValueError("opponent_score must be a non-negative integer")
    return sum(
        (mass for score, mass in score_distribution(attempts, points, probability).items() if score > opponent_score),
        Fraction(),
    )

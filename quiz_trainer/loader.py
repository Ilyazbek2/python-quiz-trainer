"""Reading questions from a JSON file and choosing some of them."""
import json
import random
from collections.abc import Iterator
from pathlib import Path

from quiz_trainer.models import Question


def read_questions(path: Path) -> Iterator[Question]:
    """Give the questions of a JSON file one by one.

    The file must hold a list of objects with the keys "text" and "answers"
    and, if you like, "hint".
    """
    with open(path, encoding='utf-8') as file:
        data = json.load(file)
    if not isinstance(data, list):
        raise ValueError(f'{path} must contain a list of questions')
    for number, item in enumerate(data, 1):
        try:
            yield Question(item['text'], item['answers'], item.get('hint', ''))
        except (KeyError, TypeError, ValueError) as error:
            raise ValueError(f'Question {number} in {path} is broken: {error!r}') from error


def pick_questions(questions: list[Question], count: int,
                   seed: int | None = None) -> list[Question]:
    """Choose count different questions in a random order.

    The same seed always gives the same choice, which is useful for tests.
    """
    generator = random.Random(seed)
    return generator.sample(questions, min(count, len(questions)))

"""One round of the quiz: counting points and saving the result."""
import json
from datetime import datetime
from pathlib import Path

from quiz_trainer.models import Question


def load_history(path: Path) -> list[dict]:
    """Read all saved results. A missing file means an empty history."""
    try:
        with open(path, encoding='utf-8') as file:
            return json.load(file)
    except FileNotFoundError:
        return []


def save_result(path: Path, score: int, answered: int) -> None:
    """Add the result of one round to the history file."""
    history = load_history(path)
    history.append({
        'date': datetime.now().isoformat(timespec='seconds'),
        'score': score,
        'answered': answered,
    })
    with open(path, 'w', encoding='utf-8') as file:
        json.dump(history, file, indent=2)


class QuizSession:
    """Counts the points of one round and saves the result when it ends.

    Use it with ``with``. The result is saved at the end, even when the player
    stops the game with Ctrl+C.
    """

    def __init__(self, history_path: Path, total: int) -> None:
        self.__history_path = history_path
        self.__total = total
        self.__score = 0
        self.__answered = 0

    @property
    def total(self) -> int:
        """How many questions this round has."""
        return self.__total

    @property
    def score(self) -> int:
        """How many answers were right so far."""
        return self.__score

    @property
    def answered(self) -> int:
        """How many questions were answered so far."""
        return self.__answered

    def check(self, question: Question, reply: str) -> bool:
        """Count the reply and say whether it was right."""
        self.__answered += 1
        correct = question.is_correct(reply)
        if correct:
            self.__score += 1
        return correct

    def __enter__(self) -> 'QuizSession':
        return self

    def __exit__(self, error_type, error, trace) -> bool:
        if self.__answered:
            save_result(self.__history_path, self.__score, self.__answered)
        return error_type is KeyboardInterrupt        # hide only Ctrl+C

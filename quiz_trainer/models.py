"""The Question class: one question and the answers that count as correct."""
import re


def normalize(text: str) -> str:
    """Make two answers easy to compare.

    Capital letters, extra spaces and a final dot do not matter:
    '  Print.  ' and 'print' are the same answer.
    """
    text = re.sub(r'\s+', ' ', text.strip().lower())
    return re.sub(r'[.!?]+$', '', text)


class Question:
    """One question, its correct answers and an optional hint."""

    def __init__(self, text: str, answers: list[str], hint: str = '') -> None:
        if not text.strip():
            raise ValueError('A question needs a text')
        if not answers:
            raise ValueError('A question needs at least one correct answer')
        self.__text = text.strip()
        self.__answers = [normalize(answer) for answer in answers]
        self.__hint = hint.strip()

    @property
    def text(self) -> str:
        """The question itself."""
        return self.__text

    @property
    def hint(self) -> str:
        """A small help, or an empty text when there is none."""
        return self.__hint

    @property
    def answer(self) -> str:
        """The first correct answer, to show it when the player is wrong."""
        return self.__answers[0]

    def is_correct(self, reply: str) -> bool:
        """Say whether the reply is one of the correct answers."""
        return normalize(reply) in self.__answers

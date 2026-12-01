"""The terminal game: ask questions, read replies, show the result."""
import argparse
import re
from pathlib import Path

from quiz_trainer.decorators import timed
from quiz_trainer.loader import pick_questions, read_questions
from quiz_trainer.models import Question
from quiz_trainer.session import QuizSession, load_history

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_QUESTIONS = ROOT / 'data' / 'questions.json'
DEFAULT_HISTORY = ROOT / 'history.json'


def ask(question: Question, number: int, session: QuizSession) -> None:
    """Ask one question. Typing a question mark shows the hint."""
    print(f'\nQuestion {number}/{session.total}: {question.text}')
    reply = input('> ')
    if re.fullmatch(r'\s*\?\s*', reply) and question.hint:
        print('Hint:', question.hint)
        reply = input('> ')
    if session.check(question, reply):
        print('Correct!')
    else:
        print(f'Not this time. The answer was: {question.answer}')


@timed
def play_round(questions: list[Question], session: QuizSession) -> None:
    """Ask all questions one after another."""
    for number, question in enumerate(questions, 1):
        ask(question, number, session)


def show_best(history_path: Path) -> None:
    """Tell the best result of all rounds played so far."""
    history = load_history(history_path)
    if history:
        best = max(result['score'] for result in history)
        rounds = 'round' if len(history) == 1 else 'rounds'
        print(f'Best score so far: {best} ({len(history)} {rounds} played)')


def build_parser() -> argparse.ArgumentParser:
    """Describe the options of the command line."""
    parser = argparse.ArgumentParser(description='Answer questions about Python.')
    parser.add_argument('--count', type=int, default=5,
                        help='how many questions to ask (default: 5)')
    parser.add_argument('--questions', type=Path, default=DEFAULT_QUESTIONS,
                        help='a JSON file with questions')
    parser.add_argument('--history', type=Path, default=DEFAULT_HISTORY,
                        help='the file where results are saved')
    parser.add_argument('--seed', type=int, default=None,
                        help='use the same random choice every time')
    return parser


def main(arguments: list[str] | None = None) -> int:
    """Run the game and return the exit code (0 means all is fine)."""
    options = build_parser().parse_args(arguments)
    try:
        questions = list(read_questions(options.questions))
    except (OSError, ValueError) as error:
        print('Cannot read the questions:', error)
        return 1
    chosen = pick_questions(questions, options.count, options.seed)
    try:
        with QuizSession(options.history, len(chosen)) as session:
            play_round(chosen, session)
    except EOFError:
        print('\nNo more input.')
    if session.answered < session.total:
        print('\nThe game stopped early.')
    print(f'\nYou scored {session.score} out of {session.answered} '
          f'in {play_round.last_seconds:.0f} seconds.')
    show_best(options.history)
    return 0

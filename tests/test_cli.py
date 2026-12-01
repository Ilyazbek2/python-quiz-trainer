import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from quiz_trainer.cli import main, play_round


def run_game(replies, arguments):
    """Play with scripted replies and return (exit code, printed text)."""
    output = io.StringIO()
    with mock.patch('builtins.input', side_effect=replies):
        with contextlib.redirect_stdout(output):
            code = main(arguments)
    return code, output.getvalue()


class GameTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.questions = self.folder / 'questions.json'
        self.history = self.folder / 'history.json'
        self.questions.write_text(json.dumps([
            {'text': 'Say a?', 'answers': ['a'], 'hint': 'The first letter.'},
        ]), encoding='utf-8')
        self.arguments = ['--questions', str(self.questions),
                          '--history', str(self.history), '--count', '1']

    def test_a_right_answer_scores_a_point(self):
        code, text = run_game(['a'], self.arguments)
        self.assertEqual(code, 0)
        self.assertIn('Correct!', text)
        self.assertIn('You scored 1 out of 1', text)

    def test_a_wrong_answer_shows_the_right_one(self):
        _, text = run_game(['b'], self.arguments)
        self.assertIn('The answer was: a', text)
        self.assertIn('You scored 0 out of 1', text)

    def test_a_question_mark_shows_the_hint_and_asks_again(self):
        _, text = run_game(['?', 'a'], self.arguments)
        self.assertIn('Hint: The first letter.', text)
        self.assertIn('You scored 1 out of 1', text)

    def test_one_round_is_called_a_round(self):
        _, text = run_game(['a'], self.arguments)
        self.assertIn('Best score so far: 1 (1 round played)', text)

    def test_the_best_score_is_shown_after_two_rounds(self):
        run_game(['b'], self.arguments)
        _, text = run_game(['a'], self.arguments)
        self.assertIn('Best score so far: 1 (2 rounds played)', text)

    def test_ctrl_c_ends_the_game_politely(self):
        code, text = run_game([KeyboardInterrupt], self.arguments)
        self.assertEqual(code, 0)
        self.assertIn('The game stopped early.', text)

    def test_the_end_of_input_does_not_crash(self):
        code, text = run_game([EOFError], self.arguments)
        self.assertEqual(code, 0)
        self.assertIn('No more input.', text)

    def test_missing_question_file_gives_a_clear_message(self):
        code, text = run_game([], ['--questions', str(self.folder / 'nothing.json')])
        self.assertEqual(code, 1)
        self.assertIn('Cannot read the questions', text)


class TimedDecoratorTests(unittest.TestCase):
    def test_the_decorated_function_keeps_its_name_and_note(self):
        self.assertEqual(play_round.__name__, 'play_round')
        self.assertIn('Ask all questions', play_round.__doc__)

    def test_the_time_of_the_last_call_is_kept(self):
        play_round([], None)
        self.assertGreaterEqual(play_round.last_seconds, 0.0)


if __name__ == '__main__':
    unittest.main()

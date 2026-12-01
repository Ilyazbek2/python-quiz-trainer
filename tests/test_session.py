import json
import tempfile
import unittest
from pathlib import Path

from quiz_trainer.models import Question
from quiz_trainer.session import QuizSession, load_history


class QuizSessionTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.history = Path(folder.name) / 'history.json'
        self.question = Question('Which keyword defines a function?', ['def'])

    def test_right_and_wrong_replies_are_counted(self):
        with QuizSession(self.history, 3) as session:
            self.assertTrue(session.check(self.question, 'DEF'))
            self.assertFalse(session.check(self.question, 'class'))
            self.assertEqual((session.score, session.answered, session.total), (1, 2, 3))

    def test_the_result_is_saved_when_the_round_ends(self):
        with QuizSession(self.history, 1) as session:
            session.check(self.question, 'def')
        results = load_history(self.history)
        self.assertEqual(len(results), 1)
        self.assertEqual((results[0]['score'], results[0]['answered']), (1, 1))

    def test_results_are_added_one_after_another(self):
        for _ in range(2):
            with QuizSession(self.history, 1) as session:
                session.check(self.question, 'def')
        self.assertEqual(len(load_history(self.history)), 2)

    def test_nothing_is_saved_when_nothing_was_answered(self):
        with QuizSession(self.history, 5):
            pass
        self.assertFalse(self.history.exists())

    def test_ctrl_c_is_hidden_but_the_result_is_saved(self):
        with QuizSession(self.history, 5) as session:
            session.check(self.question, 'def')
            raise KeyboardInterrupt
        self.assertEqual(len(load_history(self.history)), 1)

    def test_other_errors_are_not_hidden(self):
        with self.assertRaises(ZeroDivisionError):
            with QuizSession(self.history, 5) as session:
                session.check(self.question, 'def')
                1 / 0
        self.assertEqual(len(load_history(self.history)), 1)

    def test_a_missing_history_file_means_no_results(self):
        self.assertEqual(load_history(self.history), [])

    def test_the_history_file_is_readable_json(self):
        with QuizSession(self.history, 1) as session:
            session.check(self.question, 'def')
        data = json.loads(self.history.read_text(encoding='utf-8'))
        self.assertEqual(set(data[0]), {'date', 'score', 'answered'})


if __name__ == '__main__':
    unittest.main()

import inspect
import json
import tempfile
import unittest
from pathlib import Path

from quiz_trainer.cli import DEFAULT_QUESTIONS
from quiz_trainer.loader import pick_questions, read_questions
from quiz_trainer.models import Question


class ReadQuestionsTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / 'questions.json'

    def write(self, data) -> None:
        self.path.write_text(json.dumps(data), encoding='utf-8')

    def test_questions_come_one_by_one(self):
        self.write([{'text': 'Q1?', 'answers': ['a']}, {'text': 'Q2?', 'answers': ['b']}])
        questions = read_questions(self.path)
        self.assertTrue(inspect.isgenerator(questions))
        self.assertEqual(next(questions).text, 'Q1?')
        self.assertEqual(next(questions).text, 'Q2?')

    def test_the_hint_is_optional(self):
        self.write([{'text': 'Q?', 'answers': ['a'], 'hint': 'Look.'}])
        self.assertEqual(next(read_questions(self.path)).hint, 'Look.')

    def test_a_broken_question_names_its_number(self):
        self.write([{'text': 'Q1?', 'answers': ['a']}, {'text': 'Q2?'}])
        with self.assertRaisesRegex(ValueError, 'Question 2'):
            list(read_questions(self.path))

    def test_a_file_that_is_not_a_list_is_refused(self):
        self.write({'text': 'Q?', 'answers': ['a']})
        with self.assertRaises(ValueError):
            list(read_questions(self.path))

    def test_a_missing_file_is_reported(self):
        with self.assertRaises(FileNotFoundError):
            list(read_questions(Path(self.folder.name) / 'nothing.json'))


class PickQuestionsTests(unittest.TestCase):
    def setUp(self):
        self.questions = [Question(f'Q{number}?', ['a']) for number in range(10)]

    def test_the_wanted_count_is_returned(self):
        self.assertEqual(len(pick_questions(self.questions, 4, seed=1)), 4)

    def test_never_more_than_exist(self):
        self.assertEqual(len(pick_questions(self.questions, 99, seed=1)), 10)

    def test_the_same_seed_gives_the_same_choice(self):
        first = [question.text for question in pick_questions(self.questions, 5, seed=7)]
        second = [question.text for question in pick_questions(self.questions, 5, seed=7)]
        self.assertEqual(first, second)

    def test_questions_do_not_repeat(self):
        texts = [question.text for question in pick_questions(self.questions, 10, seed=3)]
        self.assertEqual(len(set(texts)), 10)


class QuestionFileTests(unittest.TestCase):
    """The real question file must always be valid."""

    def test_all_questions_load(self):
        questions = list(read_questions(DEFAULT_QUESTIONS))
        self.assertGreaterEqual(len(questions), 10)

    def test_no_question_is_asked_twice(self):
        texts = [question.text for question in read_questions(DEFAULT_QUESTIONS)]
        self.assertEqual(len(texts), len(set(texts)))


if __name__ == '__main__':
    unittest.main()

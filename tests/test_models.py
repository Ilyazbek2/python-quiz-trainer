import unittest

from quiz_trainer.models import Question, normalize


class NormalizeTests(unittest.TestCase):
    def test_ignores_case_spaces_and_a_final_dot(self):
        self.assertEqual(normalize('  Print.  '), 'print')

    def test_many_spaces_become_one(self):
        self.assertEqual(normalize('A    B'), 'a b')

    def test_symbols_inside_stay(self):
        self.assertEqual(normalize('2 ** 3'), '2 ** 3')

    def test_a_question_mark_at_the_end_is_ignored(self):
        self.assertEqual(normalize('Yes!?'), 'yes')


class QuestionTests(unittest.TestCase):
    def setUp(self):
        self.question = Question('What does len("ab") give?', ['2', 'two'], 'Count them.')

    def test_every_listed_answer_is_accepted(self):
        self.assertTrue(self.question.is_correct('2'))
        self.assertTrue(self.question.is_correct(' Two. '))

    def test_another_answer_is_refused(self):
        self.assertFalse(self.question.is_correct('3'))
        self.assertFalse(self.question.is_correct(''))

    def test_first_answer_is_shown_to_a_wrong_player(self):
        self.assertEqual(self.question.answer, '2')

    def test_hint_is_empty_when_not_given(self):
        self.assertEqual(Question('Q?', ['a']).hint, '')

    def test_empty_text_is_refused(self):
        with self.assertRaises(ValueError):
            Question('   ', ['a'])

    def test_a_question_without_answers_is_refused(self):
        with self.assertRaises(ValueError):
            Question('Q?', [])

    def test_the_text_cannot_be_changed(self):
        with self.assertRaises(AttributeError):
            self.question.text = 'something else'


if __name__ == '__main__':
    unittest.main()

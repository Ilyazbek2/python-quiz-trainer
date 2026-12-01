# Quiz Trainer

A small terminal game that asks you questions about Python.
It uses only the Python standard library, so there is nothing to install.

## Features

- The questions live in a JSON file (`data/questions.json`), so you can add your own.
- Answers are forgiving: capital letters, extra spaces and a final dot do not matter.
- Type `?` to see a hint.
- Every round is saved in `history.json`, and the best score is shown.
- Press `Ctrl+C` at any time: the game stops politely and the result is still saved.

## Quick start

You need Python 3.10 or newer. Open a terminal in the project folder and run:

```
python main.py
```

Options:

```
python main.py --count 10                      # ask 10 questions (the default is 5)
python main.py --questions my_questions.json   # use your own question file
python main.py --seed 1                        # always the same choice of questions
```

## Example

```
Question 1/3: Which list method adds an item to the end?
> ?
Hint: It starts with the letter a.
> append
Correct!

Question 2/3: What does 10 % 3 give?
> no idea
Not this time. The answer was: 1

Question 3/3: What does [10, 20, 30][-1] give?
> 30.
Correct!

You scored 2 out of 3 in 0 seconds.
Best score so far: 2 (1 round played)
```

## Add your own questions

Each question is an object in the list. `hint` is optional.

```json
{
  "text": "Which keyword starts a loop over a list?",
  "answers": ["for"],
  "hint": "It is a short word."
}
```

## Run the tests

```
python -m unittest
```

## How it is built

| File | What it shows |
|---|---|
| `quiz_trainer/models.py` | a class with private data and read-only properties; a regular expression that cleans the answers |
| `quiz_trainer/loader.py` | a generator that reads questions from a JSON file one by one |
| `quiz_trainer/session.py` | a context manager (`with`) that counts points and saves the result, even after `Ctrl+C` |
| `quiz_trainer/decorators.py` | a decorator with `functools.wraps` that measures how long the round takes |
| `quiz_trainer/cli.py` | the game loop, command line options with `argparse`, type hints and docstrings everywhere |
| `tests/` | 40 unit tests written with `unittest`, including tests with scripted keyboard input |

## Ideas for next steps

- Show the same questions in a Telegram bot: the `Question` and `QuizSession` classes
  do not depend on the terminal, so a bot could reuse them.
- Add categories and levels, or a time limit for each question.
- Keep the history in a database instead of a JSON file.

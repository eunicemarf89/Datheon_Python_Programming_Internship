"""Console Hangman: guess the hidden word before six mistakes."""
import random
from pathlib import Path

WORDS_FILE = Path(__file__).with_name("words.txt")
BACKUP_WORDS = ["python", "engineer", "variable", "function", "legon"]
MAX_MISTAKES = 6

STAGES = [
    r"""
  +---+
      |
      |
      |
     ===""",
    r"""
  +---+
  O   |
      |
      |
     ===""",
    r"""
  +---+
  O   |
  |   |
      |
     ===""",
    r"""
  +---+
  O   |
 /|   |
      |
     ===""",
    r"""
  +---+
  O   |
 /|\  |
      |
     ===""",
    r"""
  +---+
  O   |
 /|\  |
 /    |
     ===""",
    r"""
  +---+
  O   |
 /|\  |
 / \  |
     ===""",
]


def load_words(path=WORDS_FILE):
    """Return words of 5 to 10 letters, or a backup list."""
    try:
        with open(path, encoding="utf-8") as file:
            words = [line.strip().lower() for line in file]
    except OSError:
        return BACKUP_WORDS
    good = [w for w in words if w.isalpha() and 5 <= len(w) <= 10]
    return good or BACKUP_WORDS


def mask_word(word, guessed):
    """Show guessed letters and hide the rest with underscores."""
    return " ".join(c.upper() if c in guessed else "_" for c in word)


def check_guess(text, guessed):
    """Return an error message, or None if the guess is allowed."""
    if len(text) != 1 or not ("a" <= text <= "z"):
        return "Please type exactly one letter from A to Z."
    if text in guessed:
        return "You already tried that letter. No penalty."
    return None


def play_round(word):
    """Play one game and return True if the player wins."""
    guessed = set()
    mistakes = 0
    while mistakes < MAX_MISTAKES:
        print(STAGES[mistakes])
        print("Word:", mask_word(word, guessed))
        print("Tried:", ", ".join(sorted(guessed)) or "nothing yet")
        print("Mistakes left:", MAX_MISTAKES - mistakes)
        letter = input("Guess a letter: ").strip().lower()
        error = check_guess(letter, guessed)
        if error:
            print(error)
            continue
        guessed.add(letter)
        if letter not in word:
            mistakes += 1
            print("Wrong!")
        elif set(word) <= guessed:
            print(f"\n*** YOU WIN! The word was {word.upper()}. ***")
            return True
        else:
            print("Good guess!")
    print(STAGES[mistakes])
    print(f"\n--- GAME OVER. The word was {word.upper()}. ---")
    return False


def main():
    """Play rounds until the player says no."""
    words = load_words()
    print("=== HANGMAN ===")
    try:
        while True:
            play_round(random.choice(words))
            if input("Play again? (y/n): ").strip().lower() != "y":
                break
    except (KeyboardInterrupt, EOFError):
        print()
    print("Goodbye!")


if __name__ == "__main__":
    main()

import random


WORDS = [
    "apple",
    "banana",
    "python",
    "hangman",
    "planet",
    "garden",
    "window",
    "pencil",
]

LIVES = 6


def pick_word():
    return random.choice(WORDS)


def show_board(blanks, lives, guessed):
    print(" ".join(blanks))
    print(f"Lives: {lives}")
    if guessed:
        print(f"Guessed: {', '.join(guessed)}")


def read_guess(guessed):
    while True:
        letter = input("Guess a letter: ").strip().lower()
        if len(letter) != 1 or not letter.isalpha():
            print("Enter a single letter.")
            continue
        if letter in guessed:
            print(f"You already guessed '{letter}'.")
            continue
        return letter


def apply_guess(word, blanks, letter):
    found = False
    for index, character in enumerate(word):
        if character == letter:
            blanks[index] = letter
            found = True
    return found


def play():
    word = pick_word()
    blanks = ["_"] * len(word)
    lives = LIVES
    guessed = []

    while True:
        show_board(blanks, lives, guessed)
        letter = read_guess(guessed)
        guessed.append(letter)

        if apply_guess(word, blanks, letter):
            print(f"'{letter}' is in the word.")
            if "_" not in blanks:
                show_board(blanks, lives, guessed)
                print("You win.")
                print("GAME OVER")
                return
        else:
            lives -= 1
            print(f"'{letter}' is not in the word.")
            if lives == 0:
                show_board(blanks, lives, guessed)
                print(f"You lose. The word was {word}.")
                print("GAME OVER")
                return


if __name__ == "__main__":
    play()

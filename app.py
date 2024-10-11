from flask import Flask, render_template, request, redirect, url_for
import random
from werkzeug.utils import append_slash_redirect

app = Flask(__name__)

words = ['python', 'flask', 'web', 'programming', 'hangman']
hidden_word = ''
guessed_letters = []
hidden_letters = []
attempts = 0
hints = 2

@app.route('/')
def home():
    return redirect(url_for('hangman_game'))

@app.route('/hangman_game')
def hangman_game():
    global hidden_word, guessed_letters, attempts, hints, hidden_letters
    hidden_word = random.choice(words)
    guessed_letters = []
    hidden_letters = []
    attempts = 0
    hints = 2
    return render_template('hangman.html', word=get_display_word(), remaining_attempts=attempts, available_hints=get_display_hint())

# (NEW) Recieves the player's input and adds it to the word list. Input is only accepted as alphabetical characters.
@app.route('/newWord', methods=['POST'])
def get_new_word():
    global hidden_word
    new_word = ''
    for letter in request.form['newWord']:
        if letter.isalpha():
            letter = letter.lower()
            new_word += letter
    words.append(new_word)
    return render_template('hangman.html', word=get_display_word(),guessed_letters = get_display_guessed_letter(), remaining_attempts=attempts, available_hints=get_display_hint())

# TODO TASK 1
#  Implement logic that correctly processes the hidden_word and guessed_letters and
#  returns a string with letters revealed or hidden based on user guesses.
def get_display_word():
    global hidden_word, guessed_letters
    player_guess = ''
    for letter in hidden_word:
        if letter not in guessed_letters:
            player_guess += '_'+' '
        else:
            player_guess += letter + ' '
    return player_guess

# (NEW) Converts guessed letters list to a string.
def get_display_guessed_letter():
    global guessed_letters, hidden_word
    string_of_letters=''
    for letter in guessed_letters:
        if letter not in hidden_word:
            string_of_letters+=letter+' '
    return string_of_letters

# (NEW) Displays the available hints.
def get_display_hint():
    global hidden_word, guessed_letters, hints
    if hints > 0:
        return str(f'Available Hints: {hints}')
    return str(f'No Available Hints')

# TODO TASK 2
#  Ensure that guesses are only added if they haven’t already been guessed.
#  Ensure that the function returns True for correct guesses and False for incorrect guesses.
def check_correct_guess(input_letter):
    global guessed_letters
    input_letter = input_letter.lower()
    while input_letter not in guessed_letters:
        guessed_letters+=input_letter
        if input_letter not in hidden_word:
            return False
    return True

# (NEW) Allows the player two hints so long as more than 1 letter is hidden.
@app.route('/hint', methods=['POST'])
def hint():
    global hidden_word, guessed_letters, attempts, hints, hidden_letters
    hidden_letters = []
    for letter in hidden_word:
            if letter not in guessed_letters:
                hidden_letters.append(letter)

    if hints > 0 and len(hidden_letters)>1:
        rando_letter = random.choice(hidden_letters)
        guessed_letters.append(rando_letter)
        attempts += 1
        hints -= 1
    elif len(hidden_letters) == 1:
        hints = 0

    return render_template('hangman.html', word=get_display_word(),guessed_letters = get_display_guessed_letter(), remaining_attempts=attempts, available_hints=get_display_hint())

# TODO TASK 3
#  Implement the logic that tracks the number of attempts and determines if
#  the player has lost (attempts ≥ 6).
def check_lose():
    global attempts
    while attempts < 6:
        return False
    return True

# TODO TASK 4
#  Ensure that the function correctly checks if all letters in hidden_word are
#  in the guessed_letters.
def check_win():
    global hidden_word, guessed_letters
    for letter in hidden_word:
        if letter not in guessed_letters:
            return False
    return True

@app.route('/guess', methods=['POST'])
def guess():
    global hidden_word, attempts

    guessed_letter = request.form['letter']

    if not check_correct_guess(guessed_letter):
        attempts += 1

    if check_lose():
        return render_template('lose.html', word=hidden_word)

    if check_win():
        return render_template('win.html', word=hidden_word)

    return render_template('hangman.html', word=get_display_word(),guessed_letters = get_display_guessed_letter(), remaining_attempts=attempts,available_hints = get_display_hint())

if __name__ == '__main__':
    app.run(debug=True)

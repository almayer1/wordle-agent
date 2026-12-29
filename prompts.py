import random

from engine import Game
from words import load_guesses

History = list[tuple[str, list[int]]]

def render_symbolic(history: History) -> str:
    result = ""
    for i, item in enumerate(history):
        guess = item[0]
        score = item[1]
        result += f"Turn {i + 1}: " + guess + " -> "
        for num in score:
            if num == 0:
                result += "⬛"
            elif num == 1:
                result += "🟨"
            elif num == 2:
                result += "🟩"
        result += ", "
    return result

def render_explicit(history: History) -> str:
    # [(CRANE, [0, 0, 1, 1, 2]), (BRAIN, [2, 2, 2, 1, 1])]
    result = []
    for guess, score in history:
        word = []
        for letter, digit in zip(guess, score):
            if digit == 0:
                word.append(f"{letter}: not in word")
            elif digit == 1:
                word.append(f"{letter}: in word")
            else:
                word.append(f"{letter}: correct position")
        result.append(", ".join(word))
    return "\n".join(result)

def render_summary(history: History) -> dict | None:
    if len(history) == 0:
        return None
    ever_grey = set()
    ever_marked = set()
    known = [None] * Game.WORD_LENGTH
    must_include = {}
    min_counts = {}                     # NEW

    for guess, score in history:
        # Count green+yellow per letter in THIS guess
        guess_counts = {}
        for i, letter in enumerate(guess):
            if score[i] == 0:
                ever_grey.add(letter)
            elif score[i] == 1:
                ever_marked.add(letter)
                if letter not in must_include:
                    must_include[letter] = []
                must_include[letter].append(str(i + 1))
                guess_counts[letter] = guess_counts.get(letter, 0) + 1
            elif score[i] == 2:
                ever_marked.add(letter)
                known[i] = letter
                guess_counts[letter] = guess_counts.get(letter, 0) + 1

        # Update global minimum counts with this guess's counts
        for letter, cnt in guess_counts.items():
            min_counts[letter] = max(min_counts.get(letter, 0), cnt)

    ruled_out = ever_grey - ever_marked
    return {
        "known": known,
        "ruled_out": ruled_out,
        "must_include": must_include,
        "min_counts": min_counts          # NEW
    }

def is_valid_answer(word: str, summary: dict) -> bool:
    # 1. Must not contain any ruled‑out letter
    if any(c in word for c in summary["ruled_out"]):
        return False

    # 2. Must match all known (green) positions
    if not all(char == word_char for char, word_char in zip(summary["known"], word) if char is not None):
        return False

    # 3. Must contain at least the required minimum number of each letter
    for letter, min_cnt in summary["min_counts"].items():
        if word.count(letter) < min_cnt:
            return False

    # 4. Must not place a yellow‑clue letter in a forbidden position
    for letter, forbidden_positions in summary["must_include"].items():
        for pos_str in forbidden_positions:
            idx = int(pos_str) - 1
            if word[idx] == letter:
                return False

    return True

def extract_possible_answers(history: History, n=20) -> str:
    valid_guesses = load_guesses()
    summary = render_summary(history)
    if summary is None:
        return "Any valid 5 letter English word"
    possible = []
    for word in valid_guesses:
        if is_valid_answer(word, summary):
            possible.append(word)
    k = min(n, len(possible))
    if k == 0:
        return "No valid answers match the constraints."
    return ", ".join(random.sample(possible, k))

def _convert_summary(history: History) -> str:
    summary = render_summary(history)
    if summary is None:
        return ""
    known = "Known: " + "".join(letter if letter is not None else "_" for letter in summary["known"])
    ruled_out = "Ruled out: " + ", ".join(summary["ruled_out"])
    mi_parts = []
    for letter, pos in summary["must_include"].items():
        mi_parts.append(f"{letter} (not in position " + ", ".join(pos) + ")")
    must_include = "Must include: " + ", ".join(mi_parts)
    return known + ". " + ruled_out + ". " + must_include

def v1(history: History) -> str:
    task = "TASK: You are playing wordle, your goal is to guess the hidden answer\n"
    rules = "RULES: You can only guess 5 letter words. For every guess you make you will get a result. Results are structured as symbols: GUESS -> ⬛⬛🟨🟩⬛. ⬛: letter is not contained in answer, 🟨: letter is in answer but not in the correct position, 🟩: letter is in correct position\n"
    state = render_symbolic(history)
    output_format = "OUTPUT FORMAT: Output only your next guess."
    return task + rules + state + output_format

def v1_1(history: History) -> str:
    prompt = []
    task = "TASK:\n- You are playing Wordle\n- your goal is to guess the correct letter for all 5 positions 🟩🟩🟩🟩🟩 == winner"
    rules = "RULES:\n- You can only guess 5 letter words\n- Never repeat a past guess: if you previously guessed CRANE, never make that guess again as it uncovers no new information\n- Your guess must be a real English word\n- For every guess you make you will get a result\n- State is structured as symbols: \'CRANE\' -> ⬛⬛🟨🟩⬛\n- ⬛: letter is not contained in answer\n- 🟨: letter is in answer but not in the correct position\n- 🟩: letter is in correct position"
    state = "STATE:\n" + render_symbolic(history)
    output_format = "OUTPUT FORMAT:\n- Output only your 5 letter guess.\n- Example: CRANE\n- Guess can ONLY be in ascii format\n- NOT symbols or colors"
    prompt.append(task)
    prompt.append(rules)
    prompt.append(state)
    prompt.append(output_format)
    return "\n\n".join(prompt)

#reinforced word length and added row breaks
def v2(history: History) -> str:
    prompt = []
    task = "TASK: You are playing wordle, your goal is to guess the hidden answer"
    rules = "RULES: Your guess must be exactly 5 letters. For every guess you make you will get a result. Results are structured as symbols: GUESS -> ⬛⬛🟨🟩⬛. ⬛: letter is not contained in answer, 🟨: letter is in answer but not in the correct position, 🟩: letter is in correct position"
    state = "State: " + render_symbolic(history)
    output_format = "OUTPUT FORMAT: Output only your 5 letter guess"
    prompt.append(task)
    prompt.append(rules)
    prompt.append(state)
    prompt.append(output_format)
    return "\n---------------\n".join(prompt)

# change history state
def v3(history: History) -> str:
    prompt = []
    task = "TASK: You are playing wordle, your goal is to guess the hidden answer"
    rules = "RULES: Your guess must be exactly 5 letters. You must use past guesses to reason a new guess"
    state = "STATE: " + render_explicit(history)
    output_format = "OUTPUT FORMAT: Output only your 5 letter guess"
    prompt.append(task)
    prompt.append(rules)
    prompt.append(state)
    prompt.append(output_format)
    return "\n---------------\n".join(prompt)

def v4(history: History) -> str:
    prompt = []
    task = "TASK -> You are playing wordle, your goal is to guess the hidden answer"
    rules = "RULES -> Your guess must be exactly 5 letters. You must use current state to reason a new guess"
    state = "STATE -> " + _convert_summary(history)
    output_format = "OUTPUT FORMAT: Output only your 5 letter guess"
    prompt.append(task)
    prompt.append(rules)
    prompt.append(state)
    prompt.append(output_format)
    return "\n---------------\n".join(prompt)

def v4_1(history: History) -> str:
    prompt = []
    task = "TASK:\n- You are playing Wordle\n- your goal is to guess the correct letter for all 5 positions"
    rules = "RULES:\n- You can only guess 5 letter words\n- Your guess must be a real English word"
    state = "STATE:\n" + _convert_summary(history)
    strategy = "STRATEGY:\n- Avoid words with \'ruled out\' letters\n- Don't guess words with \'Must include\' letters in positions they are not in\n- Make final guess with all known letters in the same position\n- Make guess with mainly \'Must include\' letters"
    output_format = "OUTPUT FORMAT:\n- Output only your 5 letter guess.\n- Example: CRANE\n- Guess can ONLY be in ascii format"
    prompt.append(task)
    prompt.append(rules)
    prompt.append(state)
    prompt.append(strategy)
    prompt.append(output_format)
    return "\n---------------------------------------------------------------------\n".join(prompt)

# only picks a word from 20 possible answers
def v5(history: History) -> str:
    n = 20
    prompt = f"""
    TASK:
    - You are word guessing agent for the game of Wordle
    - Given 20 possible answers you pick the best one based on the context
    ----------------------------------------------------------------------------------
    RULES:
    - You are allowed to select only ONE word from the {n} words in the WORD BANK
    - You must only output that single 5 letter word
    ----------------------------------------------------------------------------------
    STATE:
    {_convert_summary(history)}
    ----------------------------------------------------------------------------------
    WORD BANK:
    {extract_possible_answers(history, n)}
    ----------------------------------------------------------------------------------
    OUTPUT:
    - Respond with only your 5 letter word selected ONLY FROM THE WORD BANK
    """
    return prompt

PROMPTS = {
    "v1": v1,
    "v1_1": v1_1,
    "v2": v2,
    "v3": v3,
    "v4": v4,
    "v4_1": v4_1,
    "v5": v5,
}

if __name__ == "__main__":
    fake = [("CRANE", [0, 0, 1, 1, 2]), ("SLOTH", [1, 0, 0, 0, 0])]
    print(v5(fake))
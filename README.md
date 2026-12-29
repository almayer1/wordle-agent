# Wordle Agent

An AI agent that plays Wordle using Qwen 2.5, an open-source language model running on my own computer through [Ollama](https://ollama.com). It comes with a test harness that replays the same 100 games against each prompt version, so I can measure whether a change helped.

**Best result:** prompt v5 with the 7-billion-parameter model won 84 of 100 games, averaging 4.26 guesses per win. The earlier versions, on the 3-billion-parameter model, won 0 or 1 of 100.

## How it works

1. `engine.py` runs the game: it checks each guess and scores every letter as absent, misplaced or correct.
2. `prompts.py` turns the guesses so far into a prompt. In v5, code first filters the word list to words that fit every clue, then offers the model up to 20 of them.
3. `agent.py` sends the prompt to the model and pulls a five-letter word out of its reply. An invalid reply uses up one of the six turns.
4. `harness.py` plays the 100 games, and `scorers.py` counts wins, guesses, invalid replies and repeats.

Every run uses the same random seed (42), so each version faces the same 100 answers. The model's replies, and v5's choice of 20 words, still vary from run to run.

## Results

| Version | Model | What changed | Wins out of 100 |
|---|---|---|---|
| v1 | 3B | Emoji feedback in the prompt | 0 |
| v1_1 | 3B | More explicit rules and output format | 0 to 1 |
| v2 | 3B | Stricter word length, clearer sections | 0 |
| v3 | 3B | Feedback written in words instead of emoji | 0 |
| v4 | 3B | Clues summarized as known, ruled-out and required letters | 0 |
| **v5** | **7B** | **Code narrows the choices to 20 words that fit the clues** | **84** |

The v5 summary and all 100 games are in [`results/`](results/). My notes on each version are in [`NOTES.md`](NOTES.md).

## What I learned

- **Prompt wording alone didn't fix it.** With the small model, new instructions mostly swapped one kind of invalid guess for another.
- **Code should handle the strict rules.** Once code did the filtering, invalid replies fell to 0.16 per game.
- **The filter earns most of the wins.** In a simulation that starts with CRANE and then picks a fitting word at random, about 87 of the same 100 games are won. The model isn't yet beating that baseline.
- **v5 changed two things at once,** the filter and the model size, so these runs can't separate their effects.

## Next steps

- Add the random-pick baseline to the harness.
- Run v5 on the 3B model to separate the two changes.
- Offer guesses that reveal more letters, not only possible answers.

## Run it yourself

You need Python 3.12 or later, [uv](https://docs.astral.sh/uv/) and Ollama running.

```bash
git clone https://github.com/almayer1/wordle-agent.git
cd wordle-agent
ollama pull qwen2.5:7b
uv run harness.py
```

The full 100 games took about 17 minutes on my computer. To run the 12 tests:

```bash
uv run pytest
```

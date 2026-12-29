# Prompt v2
### changed
- "exactly 5 letters" instead of "can only guess 5 letter words"
- Length restated in the output instruction
- Visual separators between sections
### results
- dominant failure is now the model emitting emoji feedback strings instead of words: 🟨🟨🟩🟨⬛

# Prompt v3
### changed
- state format changed to -> C: in word, R: not in word, A: correct position, N: in word, E: not in word
### results
- invalid guess lengths increased
- removed emoji guesses completely
- model emits the same handful of words regardless of state

# Prompt v4
### changed
- instead of giving each guess as state, give C_R__, ruled out: D, A, B, S, must include: I (not position 3)
- similar to how the actual wordle game handles things
- STATE -> Known: ____E. Ruled out: R, C, H, O, L, T. Must include A (not in position 3), N (not in position 4), S (not in position 1)

# Prompt v4 + Temperature Lowered
### changed
- reduced temperature from 0.8 to 0.2
### result
- low temperature is catastrophic when combined with a prompt that has a degenerate mode, and harmless otherwise.
- repeated the same guess of orchard over and over

# Prompt v1_1 + Temp 0.8
### changed
- resembles prompt v1 with more explicit rules and output guidelines
### result
- the model has a roughly fixed budget of "responses that are actually valid Wordle guesses," and prompt constraints redistribute the failures rather than reducing them.

# Prompt v5 + temp 0.8 + 7B qwen model
### changed
- instead of letting the llm pick any word it wants, I restricted it to 20 possible answers
- Using the game state and valid guesses word bank I randomly selected 20
- Gave llm the 20 choice plus state similar to prompt v4
### result
- Finally won!!!!!
- For some reason every game it used crane as it's first choice, when if just starting it's allowed to pick any valid english words
### ideas
- Instead of letting it pick any word it wants for the beginning either randomly select a word from guesses word bank, or start it the same word everytime
- My hypothesis is that starting with the same word everytime would lead to more wins as I could pick a high winning probablity word, if it just chose any valid word it could select duplicate letters leading to wasted data
- expand possible guesses from 20 to a higher number so actual correct guess doesn't get burried
- Expand possible guesses from only possible answers to include high value guesses, like they may not be valid in terms of being an answer but could uncover more info, than a possible answer would, like not restricting known letters to one position
- - This could include doing maybe 80% possible answers, and 20% high value guesses

# Code Changes
Adding a agent_config object to pass model_name, prompt, and temperature
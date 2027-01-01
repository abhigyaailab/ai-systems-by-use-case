"""Chapter 20: a time budget for speech, and what was really heard."""


def first_sound(stages):
    """Milliseconds from the caller's last word to the first sound back."""
    return sum(stages.values())


def heard(words, ms_per_word, interrupted_at_ms):
    """Keep only the words played before the caller cut in."""
    return words[:max(0, interrupted_at_ms // ms_per_word)]


if __name__ == "__main__":
    stages = {"wait for silence": 300, "finish transcript": 100, "network": 100,
              "model's first words": 350, "voice's first sound": 150}
    print(first_sound(stages), "ms")
    reply = "Your appointment is on Tuesday at ten and the fee is 40 dollars".split()
    print("caller heard:", " ".join(heard(reply, 300, 1600)))

def count_chars(text):
    return sum(1 for ch in text if not ch.isspace())


def count_lines(text):
    return sum(1 for line in text.splitlines() if line.strip())
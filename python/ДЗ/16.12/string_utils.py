
def to_upper(text):
    return text.upper()


def count_chars(text):
    return len(text)


def is_palindrome(word):
    clean_word = word.lower().replace(" ", "")
    return clean_word[::-1] == clean_word
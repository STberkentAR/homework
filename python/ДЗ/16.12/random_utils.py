import random


def random_int(start, end):
    return random.randint(start, end)


def random_list(count, start=1, end=100):
    return [random.randint(start, end) for _ in range(count)]


def shuffle_list(items):
    shuffled = items.copy()
    random.shuffle(shuffled)
    return shuffled
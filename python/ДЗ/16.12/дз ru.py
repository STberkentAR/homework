import random_utils

num = random_utils.random_int(10, 50)
print(f"Случайное число от 10 до 50: {num}")

rand_list = random_utils.random_list(5)
print(f"Случайный список из 5 элементов: {rand_list}")

shuffled_list = random_utils.shuffle_list(rand_list)
print(f"Перемешанный список: {shuffled_list}")
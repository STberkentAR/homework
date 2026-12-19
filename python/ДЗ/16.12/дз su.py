import string_utils

text = "Привет, мир!"
print(f"Исходная строка: {text}")
print(f"Верхний регистр: {string_utils.to_upper(text)}")
print(f"Количество символов: {string_utils.count_chars(text)}")

word1 = "шалаш"
word2 = "школа"
print(f"Слово '{word1}' палиндром? {string_utils.is_palindrome(word1)}")
print(f"Слово '{word2}' палиндром? {string_utils.is_palindrome(word2)}")
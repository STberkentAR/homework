#1.
'''
def is_pal(text):
    cleaned_text = " ".join(char.lower() for char in text if char.isalpha())
    return cleaned_text == cleaned_text[::-1]

user_input = input("Введите текст: ")

if is_pal(user_input):
    print("Это палиндром.")
else:
    print("Это не палиндром.")
'''

#2.
'''
def res_words(text, reserved_words):
    reserved_lower = [word.lower() for word in reserved_words]
    words = text.split()
    result_words = []
    
    for word in words:
        clean_word = word.strip('.,!?;:"\'').lower()
        if clean_word in reserved_lower:
            result_words.append(word.upper())
        else:
            result_words.append(word)
    return " ".join(result_words)

text = input("Введите текст: ")
res_input = input("Введите зарезервированные слова через пробел: ")

res_list = res_input.split()

new_text = res_words(text, res_list)
print("\nИзмененный текст:")
print(new_text)
'''

#3.
'''
def count_sentences(text):
    end_marks = ['.', '!', '?']
    count = 0
    
    for char in text:
        if char in end_marks:
            count += 1
    return count

text = input("Введите текст: ")

if text.strip():
    sentences_count = count_sentences(text)
    print(f"Количество предложений в тексте: {sentences_count}")
else:
    print("Текст пуст.")
'''
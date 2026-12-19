#1.
'''
numbers = [3, 12, 2, 4, 2, 3, 41]
setnumbers = set(numbers)

print(setnumbers)
'''

#2.
'''
def get_sets(set1, set2):
    return set1 & set2

a = {1, 2, 3, 4}
b = {3, 4, 5, 6}

result = get_sets(a, b)
print(result)
'''

#3.
'''
set1 = {3, 8, 44, 25, 6}
set2 = {65, 42, 6, 21, 8}

unset = set1 | set2

print("Первое множество:", set1)
print("Второе множество:", set2)
print("Объединение:", unset)
'''

#4.

def set_dif(set1, set2):
    return set1 - set2

a = {1, 2, 3, 4}
b = {3, 4, 5, 6}

result = set_dif(a, b)
print("Первое множество:", a)
print("Второе множество:", b)
print("Разность:", result)
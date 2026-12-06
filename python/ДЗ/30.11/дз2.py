#1.
'''
def get_min_index(numbers):
    if not numbers:
        return None
    
    min_value = min(numbers)
    min_index = numbers.index(min_value)
    
    return min_index

list1 = [124, 12, 35, 454, 99, 22]
print(get_min_index(list1))
'''

#2.
'''
def sort_numbers(text):
    words = text.split()
    
    numbers = [int(word) for word in words]
    
    numbers.sort()
    
    result = ' '.join([str(num) for num in numbers])
    
    return result

nums = "45 12 89 3 27 15"
print(sort_numbers(nums))
'''
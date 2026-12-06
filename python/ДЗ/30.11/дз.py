#1.
'''
x = int(input("Введите x: "))
y = int(input("Введите y: "))

print(x ** y)
'''

#2.
'''
count = 0
for i in range(100, 1000):
    num_str = str(i)
    
    if num_str[0] == num_str[1] or num_str[1] == num_str[2] or num_str[0] == num_str[2]:
        count += 1
        
print("Кол-во чисел с двумя одинаковыми цифрами:", count)
'''

#3.
'''
count = 0
for i in range(100, 10000):
    num_str = str(i)
    
    if len(num_str) == len(set(num_str)):
        count += 1
        
print("Кол-во чисел у которых все цифры разные:", count)
'''

#4.
'''
unum = input("Введите целое число: ")
result = ""

for i in unum:
    if i != "3" and i != "6":
        result += i

print("Результат:", result)
'''
import constants

radius = 10
circumference = 2 * constants.PI * radius
print(f"Длина окружности радиусом {radius}: {circumference:.2f}")

mass = 1.5
energy = mass * (constants.SPEED_OF_LIGHT**2)
print(f"Энергия массы {mass} кг: {energy:.2e} Дж")

m1 = 70  
m2 = 70  
distance = 1  
force = constants.GRAVITY * (m1 * m2) / (distance**2)
print(f"Сила притяжения двух тел по 70 кг на расстоянии 1 м: {force:.2e} Н")
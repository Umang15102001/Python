
import math

def area(radius):
    return math.pi * radius ** 2

def circumference(radius):
    return 2 * math.pi * radius

if __name__ == "__main__":
    radius = 2
    circle_area = area(radius)
    circle_circumference = circumference(radius)
    print(f"Area: {circle_area}") 
    print(f"Circumference: {circle_circumference}") 
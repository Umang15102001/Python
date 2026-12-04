import circle

def main():
    radius = 2
    circle_area = circle.area(radius)
    circle_circumference = circle.circumference(radius)
    print(f"Area: {circle_area}")
    print(f"Circumference: {circle_circumference}")

if __name__ == "__main__":
    main()
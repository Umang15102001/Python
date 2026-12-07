"""Menu-driven student information manager for Yoobee."""

import database


def prompt(label):
    return input(label).strip()


def read_positive_int(label):
    """Ask for a whole number greater than zero, or return None."""
    raw = prompt(label)
    if not raw.isdigit() or int(raw) <= 0:
        print("Enter a whole number greater than 0.")
        return None
    return int(raw)


def read_required_text(label):
    """Ask for non-empty text, or return None."""
    value = prompt(label)
    if not value:
        print("This field cannot be empty.")
        return None
    return value


def add_student():
    name = read_required_text("Name: ")
    if name is None:
        return
    address = read_required_text("Address: ")
    if address is None:
        return
    age = read_positive_int("Age: ")
    if age is None:
        return
    student_id = database.add_student(name, address, age)
    print(f"Student added. ID: {student_id}")


def update_student():
    student_id = read_positive_int("Student ID: ")
    if student_id is None:
        return
    address = read_required_text("New address: ")
    if address is None:
        return
    age = read_positive_int("New age: ")
    if age is None:
        return
    if database.update_student(student_id, address, age):
        print("Student updated.")
    else:
        print("Student not found.")


def delete_student():
    student_id = read_positive_int("Student ID: ")
    if student_id is None:
        return
    if database.delete_student(student_id):
        print("Student deleted.")
    else:
        print("Student not found.")


def query_student():
    name = read_required_text("Name: ")
    if name is None:
        return
    matches = database.find_students_by_name(name)
    if not matches:
        print("Student not found.")
        return
    for student in matches:
        print(
            f"ID: {student['id']}, Name: {student['name']}, "
            f"Address: {student['address']}, Age: {student['age']}"
        )


def main():
    actions = {
        "1": add_student,
        "2": update_student,
        "3": delete_student,
        "4": query_student,
    }
    while True:
        print()
        print("Yoobee Student Information")
        print("1. Add a new student")
        print("2. Update address and age by ID")
        print("3. Delete a student by ID")
        print("4. Query a student by name")
        print("5. Quit")
        choice = prompt("Choose an option: ")
        if choice == "5":
            print("Goodbye.")
            return
        action = actions.get(choice)
        if action is None:
            print("Choose a number from 1 to 5.")
            continue
        action()


if __name__ == "__main__":
    main()

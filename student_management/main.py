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


def format_students(students):
    """Render student rows as an aligned table."""
    columns = ("ID", "Name", "Address", "Age")
    rows = [
        (
            str(student["id"]),
            student["name"],
            student["address"],
            str(student["age"]),
        )
        for student in students
    ]
    widths = [
        max(len(columns[index]), *(len(row[index]) for row in rows))
        for index in range(len(columns))
    ]
    line = "  ".join(
        heading.ljust(widths[index]) for index, heading in enumerate(columns)
    )
    rule = "  ".join("-" * width for width in widths)
    body = [
        "  ".join(value.ljust(widths[index]) for index, value in enumerate(row))
        for row in rows
    ]
    return "\n".join([line, rule, *body])


def show_students(students, empty_message):
    if not students:
        print(empty_message)
        return
    print(format_students(students))
    label = "student" if len(students) == 1 else "students"
    print(f"\n{len(students)} {label}")


def query_student():
    name = read_required_text("Name: ")
    if name is None:
        return
    show_students(database.find_students_by_name(name), "Student not found.")


def list_students():
    show_students(database.list_students(), "No students found.")


def main():
    actions = {
        "1": add_student,
        "2": update_student,
        "3": delete_student,
        "4": query_student,
        "5": list_students,
    }
    while True:
        print()
        print("Yoobee Student Information")
        print("1. Add a new student")
        print("2. Update address and age by ID")
        print("3. Delete a student by ID")
        print("4. Query a student by name")
        print("5. List all students")
        print("6. Quit")
        choice = prompt("Choose an option: ")
        if choice == "6":
            print("Goodbye.")
            return
        action = actions.get(choice)
        if action is None:
            print("Choose a number from 1 to 6.")
            continue
        action()


if __name__ == "__main__":
    main()

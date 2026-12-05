def read_text(prompt):
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("Invalid input. Please enter a value.")


def read_severity(prompt):
    while True:
        raw = input(prompt).strip()
        try:
            severity = int(raw)
        except ValueError:
            print("Invalid severity. Enter a whole number from 1 to 5.")
            continue
        if 1 <= severity <= 5:
            return severity
        print("Invalid severity. Enter a whole number from 1 to 5.")


def read_positive_number(prompt):
    while True:
        raw = input(prompt).strip()
        try:
            number = float(raw)
        except ValueError:
            print("Invalid number. Enter a number greater than 0.")
            continue
        if number > 0:
            return number
        print("Invalid number. Enter a number greater than 0.")


def read_yes_no(prompt):
    while True:
        answer = input(prompt).strip().lower()
        if answer == "yes":
            return True
        if answer == "no":
            return False
        print("Invalid input. Enter yes or no.")


def yes_no(flag):
    if flag:
        return "Yes"
    return "No"


def main():
    project_name = read_text("Enter the project name: ")
    bug_id = read_text("Enter the bug ID: ")
    description = read_text("Enter the bug description: ")
    severity = read_severity("Enter the bug severity score (1-5): ")
    estimated_hours = read_positive_number("Enter the estimated hours required to fix the bug: ")
    hourly_rate = read_positive_number("Enter the developer's hourly rate: ")
    reproducible = read_yes_no("Is the bug reproducible (yes or no)? ")

    fixing_cost = estimated_hours * hourly_rate
    testing_hours = estimated_hours * 0.25
    total_hours = estimated_hours + testing_hours
    total_cost = total_hours * hourly_rate

    is_critical = severity >= 4
    long_fix = estimated_hours > 8
    expensive = total_cost > 1000
    urgent = is_critical and reproducible

    print()
    print("========== Bug Report ==========")
    print(f"Project:         {project_name}")
    print(f"Bug ID:          {bug_id}")
    print(f"Description:     {description}")
    print(f"Severity:        {severity}")
    print(f"Reproducible:    {yes_no(reproducible)}")
    print(f"Fixing hours:    {estimated_hours:.2f}")
    print(f"Testing hours:   {testing_hours:.2f}")
    print(f"Total hours:     {total_hours:.2f}")
    print(f"Hourly rate:     ${hourly_rate:,.2f}")
    print(f"Fixing cost:     ${fixing_cost:,.2f}")
    print(f"Total cost:      ${total_cost:,.2f}")
    print(f"Critical:        {yes_no(is_critical)}")
    print(f"Long fix:        {yes_no(long_fix)}")
    print(f"Cost over $1000: {yes_no(expensive)}")
    print(f"Urgent:          {yes_no(urgent)}")
    print("================================")


if __name__ == "__main__":
    main()

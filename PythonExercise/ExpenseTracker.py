INVALID_INPUT = "Invalid input. Please use ADD, TOTAL, AVERAGE, or EXIT."
UNKNOWN_CATEGORY = (
    "Unknown category. Use Food, Utilities, Entertainment, Transportation, or Healthcare."
)

CATEGORIES = ("Food", "Utilities", "Entertainment", "Transportation", "Healthcare")


def new_expenses():
    return {category: [] for category in CATEGORIES}


def normalize_category(name):
    target = name.strip().lower()
    for category in CATEGORIES:
        if category.lower() == target:
            return category
    return None


def add_expense(expenses, category, amount):
    category = normalize_category(category)
    if category is None:
        print(UNKNOWN_CATEGORY)
        return
    if amount <= 0:
        print("Invalid amount. Please enter a number greater than 0.")
        return
    expenses[category].append(amount)
    print(f"Added ${amount:.2f} to {category}.")


def category_total(expenses, category):
    category = normalize_category(category)
    if category is None:
        return None
    return sum(expenses[category])


def category_summaries(expenses):
    summaries = []
    for category in CATEGORIES:
        amounts = expenses[category]
        total = sum(amounts)
        count = len(amounts)
        average = total / count if count else 0
        summaries.append(
            {"category": category, "total": total, "count": count, "average": average}
        )
    return summaries


def read_required(prompt):
    value = input(prompt).strip()
    if not value:
        print("Invalid input. Please enter a value.")
        return None
    return value


def read_amount(prompt):
    raw = read_required(prompt)
    if raw is None:
        return None
    try:
        return float(raw)
    except ValueError:
        print(f"Invalid amount. '{raw}' is not a number.")
        return None


def handle_add(expenses):
    category = read_required("Enter category: ")
    if category is None:
        return
    amount = read_amount("Enter amount: ")
    if amount is None:
        return
    add_expense(expenses, category, amount)


def handle_total(expenses):
    category = read_required("Enter category: ")
    if category is None:
        return
    total = category_total(expenses, category)
    if total is None:
        print(UNKNOWN_CATEGORY)
        return
    name = normalize_category(category)
    print(f"{name} total: ${total:.2f}")


def print_summaries(expenses):
    print("Category averages:")
    for summary in category_summaries(expenses):
        print(
            f"{summary['category']}: total ${summary['total']:.2f}, "
            f"count {summary['count']}, average ${summary['average']:.2f}"
        )


def main():
    expenses = new_expenses()
    while True:
        command = input("Enter command (ADD, TOTAL, AVERAGE, EXIT): ").strip().upper()
        if not command:
            print(INVALID_INPUT)
            continue
        if command in ("EXIT", "QUIT"):
            break
        if command == "ADD":
            handle_add(expenses)
        elif command == "TOTAL":
            handle_total(expenses)
        elif command == "AVERAGE":
            print_summaries(expenses)
        else:
            print(INVALID_INPUT)


if __name__ == "__main__":
    main()

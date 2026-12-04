INVALID_INPUT = (
    "Invalid input. Please use ADD, REMOVE, SEARCH, or LIST."
)


def format_book(book):
    return f"Code: {book['code']} | Title: {book['title']} | Author: {book['author']}"


def find_book_by_title(books, title):
    target = title.strip().lower()
    for book in books:
        if book["title"].lower() == target:
            return book
    return None


def find_book_to_remove(books, query):
    target = query.strip().lower()
    for book in books:
        if book["code"].lower() == target:
            return book
    for book in books:
        if book["title"].lower() == target:
            return book
    return None


def find_matching_books(books, query):
    target = query.strip().lower()
    matches = []
    for book in books:
        haystack = f"{book['code']} {book['title']} {book['author']}".lower()
        if target in haystack:
            matches.append(book)
    return matches


def add_book(books, title, author, state):
    existing = find_book_by_title(books, title)
    if existing is not None:
        print(f"Book already exists: {format_book(existing)}")
        return
    code = f"BK{state['next_number']:03d}"
    state["next_number"] += 1
    book = {"code": code, "title": title, "author": author}
    books.append(book)
    print(f"Book added: {format_book(book)}")


def remove_book(books, query):
    existing = find_book_to_remove(books, query)
    if existing is None:
        print("Book not found")
        return
    books.remove(existing)
    print(f"Book removed: {format_book(existing)}")


def search_books(books, query):
    matches = find_matching_books(books, query)
    if not matches:
        print("Book not found")
        return
    print(f"Books found: {len(matches)}")
    for book in matches:
        print(format_book(book))


def list_books(books):
    if not books:
        print("No books in the collection.")
        return
    print(f"Books in collection: {len(books)}")
    for book in books:
        print(format_book(book))


def read_required(prompt):
    value = input(prompt).strip()
    if not value:
        print("Invalid input. Please enter a value.")
        return None
    return value


def handle_add(books, state):
    title = read_required("Enter title: ")
    if title is None:
        return
    author = read_required("Enter author: ")
    if author is None:
        return
    add_book(books, title, author, state)


def handle_remove(books):
    query = read_required("Enter book name or code: ")
    if query is None:
        return
    remove_book(books, query)


def handle_search(books):
    query = read_required("Enter a word from the title, author, or code: ")
    if query is None:
        return
    search_books(books, query)


def main():
    books = []
    state = {"next_number": 1}
    while True:
        command = input("Enter command (ADD, REMOVE, SEARCH, LIST, EXIT): ").strip().upper()
        if not command:
            print(INVALID_INPUT)
            continue
        if command in ("EXIT", "QUIT"):
            break
        if command == "ADD":
            handle_add(books, state)
        elif command == "REMOVE":
            handle_remove(books)
        elif command == "SEARCH":
            handle_search(books)
        elif command == "LIST":
            list_books(books)
        else:
            print(INVALID_INPUT)


if __name__ == "__main__":
    main()

def parse_scores(raw_input):
    cleaned = raw_input.strip().strip("[]")
    if not cleaned:
        print("Error: Please enter at least one score.")
        return None

    scores = []
    for part in cleaned.split(","):
        token = part.strip()
        if not token:
            print("Error: A number is missing between commas.")
            return None
        try:
            if "." in token:
                score = float(token)
            else:
                score = int(token)
        except ValueError:
            print(f"Error: '{token}' must be an int or a float.")
            return None
        scores.append(score)
    return scores


def grade_score(score):
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    elif score >= 60:
        return "D"
    else:
        return "F"


def assign_grades(scores):
    results = []
    for score in scores:
        results.append((score, grade_score(score)))
    return results


def print_results(results):
    for score, grade in results:
        print(f"Score: {score:.1f} Grade: {grade}")


def main():
    raw_input = input("Enter scores (format: score1,score2,score3,...): ")
    scores = parse_scores(raw_input)
    if scores is None:
        return
    results = assign_grades(scores)
    print_results(results)


if __name__ == "__main__":
    main()

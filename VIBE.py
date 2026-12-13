# Isabel Correa
# CIS261
# WK10 VIBE coding

"""Student Grade Calculator."""

from __future__ import annotations

from pathlib import Path
from typing import TypedDict


DATA_FILE = Path("student_grades.txt")
ESCAPE_KEY = "\x1b"


class StudentRecord(TypedDict):
    """Dictionary structure used for each student record."""

    name: str
    id: str
    test1: float
    test2: float
    test3: float
    average: float
    grade: str


def calculate_average(test1: float, test2: float, test3: float) -> float:
    """Calculate the average of three test scores."""
    return (test1 + test2 + test3) / 3


def calculate_letter_grade(average: float) -> str:
    """Convert an average score to a letter grade."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def create_student_record(
    name: str,
    student_id: str,
    test1: float,
    test2: float,
    test3: float,
) -> StudentRecord:
    """Create a student dictionary with calculated values."""
    average = calculate_average(test1, test2, test3)
    return {
        "name": name,
        "id": student_id,
        "test1": test1,
        "test2": test2,
        "test3": test3,
        "average": average,
        "grade": calculate_letter_grade(average),
    }


def to_file_line(student: StudentRecord) -> str:
    """Return a student's pipe-delimited file representation."""
    return (
        f"{student['name']}|{student['id']}|{student['test1']:.2f}|"
        f"{student['test2']:.2f}|{student['test3']:.2f}|"
        f"{student['average']:.2f}|{student['grade']}"
    )


def validate_score(value: str) -> float:
    """Prompt for a score and validate it as a number from 0 to 100."""
    try:
        score = float(value)
    except ValueError as exc:
        raise ValueError("Score must be a number.") from exc

    if not 0 <= score <= 100:
        raise ValueError("Score must be between 0 and 100.")
    return score


def add_student(students: list[StudentRecord]) -> bool:
    """Prompt for and add one student. Return False if ESC is pressed."""
    print("\nAdd a new student (press ESC and Enter to cancel).")
    name = input("Student name: ").strip()
    if name == ESCAPE_KEY:
        return False
    student_id = input("Student ID: ").strip()
    if student_id == ESCAPE_KEY:
        return False

    if not name or not student_id:
        print("Error: Name and ID cannot be empty.")
        return True
    if "|" in name or "|" in student_id:
        print("Error: Name and ID cannot contain '|'.")
        return True

    scores: list[float] = []
    for test_number in range(1, 4):
        value = input(f"Test {test_number} score: ").strip()
        if value == ESCAPE_KEY:
            return False
        try:
            scores.append(validate_score(value))
        except ValueError as exc:
            print(f"Error: {exc}")
            return True

    student = create_student_record(name, student_id, *scores)
    students.append(student)
    print(
        f"Added {student['name']}: average {student['average']:.2f}, "
        f"grade {student['grade']}."
    )
    return True


def display_students(students: list[StudentRecord]) -> None:
    """Display all students in a formatted table."""
    if not students:
        print("\nNo student records available.")
        return

    print("\nStudent Records")
    print("-" * 82)
    print(
        f"{'Name':<20} {'ID':<12} {'Test 1':>8} {'Test 2':>8} "
        f"{'Test 3':>8} {'Average':>10} {'Grade':>7}"
    )
    print("-" * 82)
    for student in students:
        print(
            f"{student['name']:<20} {student['id']:<12} "
            f"{student['test1']:>8.2f} {student['test2']:>8.2f} "
            f"{student['test3']:>8.2f} {student['average']:>10.2f} "
            f"{student['grade']:>7}"
        )
    print("-" * 82)


def calculate_class_statistics(
    students: list[StudentRecord],
) -> tuple[float, float, float] | None:
    """Return (highest, lowest, class average), or None when no records exist."""
    if not students:
        return None

    averages = [student["average"] for student in students]
    return max(averages), min(averages), sum(averages) / len(averages)


def display_class_statistics(students: list[StudentRecord]) -> None:
    """Display class statistics."""
    statistics = calculate_class_statistics(students)
    if statistics is None:
        print("\nNo student records available for statistics.")
        return

    highest, lowest, class_average = statistics
    print("\nClass Statistics")
    print(f"Highest average: {highest:.2f}")
    print(f"Lowest average:  {lowest:.2f}")
    print(f"Class average:   {class_average:.2f}")


def search_student(students: list[StudentRecord]) -> None:
    """Search for a student by name, ignoring case."""
    search_name = input("\nEnter student name to search: ").strip()
    if search_name == ESCAPE_KEY:
        return

    matches = [
        student
        for student in students
        if student["name"].casefold() == search_name.casefold()
    ]
    if not matches:
        print(f"No student found with the name '{search_name}'.")
        return

    print(f"\nFound {len(matches)} match(es):")
    display_students(matches)


def save_students(
    students: list[StudentRecord],
    file_path: Path = DATA_FILE,
) -> bool:
    """Save all records to the pipe-delimited file."""
    try:
        with file_path.open("w", encoding="utf-8") as file:
            for student in students:
                file.write(to_file_line(student) + "\n")
    except OSError as exc:
        print(f"Error saving student records: {exc}")
        return False

    print(f"Saved {len(students)} student record(s) to {file_path}.")
    return True


def load_students(file_path: Path = DATA_FILE) -> list[StudentRecord]:
    """Load records from the pipe-delimited file."""
    if not file_path.exists():
        return []

    students: list[StudentRecord] = []
    try:
        with file_path.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                line = line.strip()
                if not line:
                    continue
                fields = line.split("|")
                if len(fields) != 7:
                    raise ValueError("expected 7 pipe-delimited fields")

                name, student_id, test1, test2, test3, average, grade = fields
                test_scores = [
                    validate_score(test1),
                    validate_score(test2),
                    validate_score(test3),
                ]
                student = create_student_record(name, student_id, *test_scores)

                if student["average"] != round(float(average), 2):
                    raise ValueError("saved average does not match test scores")
                if student["grade"] != grade:
                    raise ValueError("saved grade does not match average")
                students.append(student)
    except (OSError, UnicodeError, ValueError) as exc:
        print(f"Error loading student records: {exc}")
        return []

    if students:
        print(f"Loaded {len(students)} student record(s) from {file_path}.")
    return students


def print_menu() -> None:
    """Display the main menu."""
    print(
        "\nStudent Grade Calculator\n"
        "1. Add a student\n"
        "2. Display all students\n"
        "3. Display class statistics\n"
        "4. Search for a student\n"
        "5. Save records\n"
        "ESC. Exit"
    )


def main() -> None:
    """Run the student grade calculator."""
    students = load_students()
    print("WELCOME TO STUDENT GRADE CALCULATOR")
    print("Press ESC and Enter at any prompt to exit.")

    while True:
        print_menu()
        choice = input("Enter choice: ").strip()

        if choice == ESCAPE_KEY:
            break
        if choice == "1":
            if not add_student(students):
                break
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            display_class_statistics(students)
        elif choice == "4":
            search_student(students)
        elif choice == "5":
            save_students(students)
        else:
            print("Invalid choice. Enter 1-5 or ESC.")

    save_students(students)
    print("Goodbye!")


if __name__ == "__main__":
    main()

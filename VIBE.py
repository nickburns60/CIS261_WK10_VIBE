#Nick Burns
#CIS261
#VIBE Coding

import csv
import os
import sys
from dataclasses import dataclass
from pathlib import Path


STUDENT_FILE = Path(__file__).with_name("student_grades.txt")
STUDENT_FIELDS = (
    "name",
    "id",
    "test1",
    "test2",
    "test3",
    "average",
    "grade",
)


@dataclass
class StudentRecord:
    name: str
    student_id: str
    test_1: float
    test_2: float
    test_3: float
    average_score: float
    letter_grade: str


def calculate_grade(test_1: float, test_2: float, test_3: float) -> tuple[float, str]:
    """Return the average of three scores and its corresponding letter grade."""
    average = (test_1 + test_2 + test_3) / 3
    if average >= 90:
        letter_grade = "A"
    elif average >= 80:
        letter_grade = "B"
    elif average >= 70:
        letter_grade = "C"
    elif average >= 60:
        letter_grade = "D"
    else:
        letter_grade = "F"

    return average, letter_grade


def create_student(
    name: str, student_id: str, test_1: float, test_2: float, test_3: float
) -> StudentRecord:
    test_1 = round(test_1, 2)
    test_2 = round(test_2, 2)
    test_3 = round(test_3, 2)
    average, letter_grade = calculate_grade(test_1, test_2, test_3)
    return StudentRecord(
        name, student_id, test_1, test_2, test_3, average, letter_grade
    )


def get_score(test_number: int) -> float:
    while True:
        score_text = input(f"Enter Test {test_number} score (0-100): ").strip()
        try:
            score = float(score_text)
        except ValueError:
            print("Please enter a valid number.")
            continue

        if 0 <= score <= 100:
            return score
        print("Score must be between 0 and 100.")


def display_student_table(students: list[StudentRecord]) -> None:
    if not students:
        print("No student records found.")
        return

    headers = ("Name", "Student ID", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    rows = [
        (
            student.name,
            student.student_id,
            f"{student.test_1:.2f}",
            f"{student.test_2:.2f}",
            f"{student.test_3:.2f}",
            f"{student.average_score:.2f}",
            student.letter_grade,
        )
        for student in students
    ]
    widths = [
        max(len(headers[index]), *(len(row[index]) for row in rows))
        for index in range(len(headers))
    ]

    print(" | ".join(header.ljust(widths[i]) for i, header in enumerate(headers)))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(" | ".join(value.ljust(widths[i]) for i, value in enumerate(row)))


def add_student(students: dict[str, StudentRecord]) -> None:
    name = input("Enter student name: ").strip()
    if not name:
        print("Student name cannot be blank.")
        return

    student_id = input("Enter student ID: ").strip()
    if not student_id:
        print("Student ID cannot be blank.")
        return
    if student_id in students:
        print("That student ID is already in use.")
        return

    student = create_student(
        name, student_id, get_score(1), get_score(2), get_score(3)
    )
    students[student_id] = student
    print(f"Added {name}.")
    save_students(students)


def search_student_by_name(students: dict[str, StudentRecord]) -> None:
    name = input("Enter student name to search for: ").strip()
    if not name:
        print("Student name cannot be blank.")
        return

    matches = [
        student
        for student in students.values()
        if student.name.casefold() == name.casefold()
    ]
    if not matches:
        print("No students found with that name.")
        return
    display_student_table(matches)


def display_class_statistics(students: dict[str, StudentRecord]) -> None:
    if not students:
        print("Class statistics are unavailable because there are no student records.")
        return

    records = list(students.values())
    highest = max(student.average_score for student in records)
    lowest = min(student.average_score for student in records)
    highest_names = ", ".join(
        student.name for student in records if student.average_score == highest
    )
    lowest_names = ", ".join(
        student.name for student in records if student.average_score == lowest
    )
    class_average = sum(student.average_score for student in records) / len(records)

    print(f"Highest average: {highest:.2f} ({highest_names})")
    print(f"Lowest average: {lowest:.2f} ({lowest_names})")
    print(f"Class average: {class_average:.2f}")


def save_students(students: dict[str, StudentRecord]) -> bool:
    try:
        with STUDENT_FILE.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=STUDENT_FIELDS, delimiter="|")
            writer.writeheader()
            for student in students.values():
                writer.writerow(
                    {
                        "name": student.name,
                        "id": student.student_id,
                        "test1": f"{student.test_1:.2f}",
                        "test2": f"{student.test_2:.2f}",
                        "test3": f"{student.test_3:.2f}",
                        "average": f"{student.average_score:.2f}",
                        "grade": student.letter_grade,
                    }
                )
    except OSError as error:
        print(f"Could not save student records: {error}")
        return False

    print(f"Saved {len(students)} student record(s) to {STUDENT_FILE.name}.")
    return True


def load_students() -> dict[str, StudentRecord]:
    students: dict[str, StudentRecord] = {}
    try:
        file = STUDENT_FILE.open("r", newline="", encoding="utf-8")
    except FileNotFoundError:
        return students

    with file:
        reader = csv.DictReader(file, delimiter="|")
        if tuple(reader.fieldnames or ()) != STUDENT_FIELDS:
            raise ValueError(f"{STUDENT_FILE.name} has an invalid or missing header.")

        for row in reader:
            line_number = reader.line_num
            if any(row.get(field) is None for field in STUDENT_FIELDS):
                raise ValueError(
                    f"Missing data in {STUDENT_FILE.name} at line {line_number}."
                )
            name = row["name"].strip()
            student_id = row["id"].strip()
            if not name or not student_id:
                raise ValueError(
                    f"Missing name or ID in {STUDENT_FILE.name} at line {line_number}."
                )
            if student_id in students:
                raise ValueError(f"Duplicate student ID at line {line_number}.")

            try:
                test_1 = float(row["test1"])
                test_2 = float(row["test2"])
                test_3 = float(row["test3"])
                saved_average = float(row["average"])
            except ValueError as error:
                raise ValueError(
                    f"Invalid score data in {STUDENT_FILE.name} at line {line_number}."
                ) from error

            if any(not 0 <= score <= 100 for score in (test_1, test_2, test_3)):
                raise ValueError(f"Score out of range at line {line_number}.")

            calculated_average, calculated_grade = calculate_grade(
                test_1, test_2, test_3
            )
            if (
                saved_average not in (calculated_average, round(calculated_average, 2))
                or row["grade"] != calculated_grade
            ):
                raise ValueError(f"Calculated grade mismatch at line {line_number}.")
            student = create_student(name, student_id, test_1, test_2, test_3)
            students[student_id] = student

    return students


def get_menu_choice() -> str:
    prompt = "Choose 1-5, or press ESC to exit: "
    if not sys.stdin.isatty():
        choice = input(prompt).strip()
        return "\x1b" if choice.casefold() == "esc" or choice == "\x1b" else choice

    print(prompt, end="", flush=True)
    if os.name == "nt":
        import msvcrt

        choice = msvcrt.getwch()
        if choice in ("\x00", "\xe0"):
            msvcrt.getwch()
            choice = ""
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        previous_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setraw(file_descriptor)
            choice = sys.stdin.read(1)
        finally:
            termios.tcsetattr(file_descriptor, termios.TCSADRAIN, previous_settings)

    print()
    return choice


def main() -> int:
    try:
        students = load_students()
    except (OSError, ValueError, csv.Error) as error:
        print(f"Could not load student records: {error}")
        return 1

    if STUDENT_FILE.exists():
        print(f"Loaded {len(students)} student record(s) from {STUDENT_FILE.name}.")
    else:
        print("No saved records found; starting with an empty class.")

    menu = (
        "\nStudent Records Menu\n"
        "1. Add student record\n"
        "2. Display all students\n"
        "3. Display class statistics\n"
        "4. Search by student name\n"
        "5. Save all student records"
    )

    while True:
        print(menu)
        choice = get_menu_choice()

        if choice == "1":
            add_student(students)
        elif choice == "2":
            display_student_table(list(students.values()))
        elif choice == "3":
            display_class_statistics(students)
        elif choice == "4":
            search_student_by_name(students)
        elif choice == "5":
            save_students(students)
        elif choice == "\x1b":
            save_students(students)
            print("Goodbye.")
            return 0
        else:
            print("Invalid choice. Please choose 1-5 or press ESC.")


if __name__ == "__main__":
    raise SystemExit(main())

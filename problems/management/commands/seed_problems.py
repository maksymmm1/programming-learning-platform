
from django.core.management.base import BaseCommand
from django.db import transaction

from problems.models import Category, Problem
from execution.models import TestCase


PROBLEMS = [
    {
        "category": "Python Basics",
        "title": "Check Even or Odd",
        "difficulty": Problem.Difficulty.EASY,
        "description": (
            "Given an integer, determine whether it is even or odd."
        ),
        "input_description": "A single integer n.",
        "output_description": 'Print "Even" if n is even, otherwise print "Odd".',
        "constraints": "-10^9 <= n <= 10^9",
        "example_input": "7",
        "example_output": "Odd",
        "tests": [
            ("7", "Odd", False),
            ("4", "Even", True),
            ("0", "Even", True),
            ("-3", "Odd", True),
        ],
    },
    {
        "category": "Conditions",
        "title": "Find the Largest Number",
        "difficulty": Problem.Difficulty.EASY,
        "description": "Given three integers, find the largest one.",
        "input_description": "Three integers separated by spaces.",
        "output_description": "Print the largest integer.",
        "constraints": "-10^9 <= a, b, c <= 10^9",
        "example_input": "5 12 8",
        "example_output": "12",
        "tests": [
            ("5 12 8", "12", False),
            ("10 3 7", "10", True),
            ("-5 -2 -9", "-2", True),
            ("4 4 4", "4", True),
        ],
    },
    {
        "category": "Loops",
        "title": "Calculate Factorial",
        "difficulty": Problem.Difficulty.MEDIUM,
        "description": (
            "Given a non-negative integer n, calculate its factorial."
        ),
        "input_description": "A single non-negative integer n.",
        "output_description": "Print n factorial.",
        "constraints": "0 <= n <= 12",
        "example_input": "5",
        "example_output": "120",
        "tests": [
            ("5", "120", False),
            ("0", "1", True),
            ("1", "1", True),
            ("6", "720", True),
        ],
    },
    {
        "category": "Lists and Dictionaries",
        "title": "Sum of List Elements",
        "difficulty": Problem.Difficulty.EASY,
        "description": (
            "Given a list of integers, calculate the sum of its elements."
        ),
        "input_description": (
            "The first line contains n. "
            "The second line contains n integers."
        ),
        "output_description": "Print the sum of all elements.",
        "constraints": "1 <= n <= 1000",
        "example_input": "4\n1 2 3 4",
        "example_output": "10",
        "tests": [
            ("4\n1 2 3 4", "10", False),
            ("3\n-1 5 2", "6", True),
            ("1\n0", "0", True),
            ("5\n1 1 1 1 1", "5", True),
        ],
    },
    {
        "category": "Python Basics",
        "title": "Count Vowels",
        "difficulty": Problem.Difficulty.MEDIUM,
        "description": (
            "Given a lowercase English string, count its vowels. "
            "The vowels are a, e, i, o, and u."
        ),
        "input_description": "A single lowercase English string.",
        "output_description": "Print the number of vowels.",
        "constraints": "1 <= length of string <= 1000",
        "example_input": "education",
        "example_output": "5",
        "tests": [
            ("education", "5", False),
            ("hello", "2", True),
            ("rhythm", "0", True),
            ("aeiou", "5", True),
        ],
    },
    {
        "category": "Python Basics",
        "title": "Reverse a String",
        "difficulty": Problem.Difficulty.EASY,
        "description": "Given a string, print it in reverse order.",
        "input_description": "A single line containing a string.",
        "output_description": "Print the reversed string.",
        "constraints": "1 <= length of string <= 1000",
        "example_input": "python",
        "example_output": "nohtyp",
        "tests": [
            ("python", "nohtyp", False),
            ("hello", "olleh", True),
            ("a", "a", True),
            ("12345", "54321", True),
        ],
    },
    {
        "category": "Lists and Dictionaries",
        "title": "Find Maximum in a List",
        "difficulty": Problem.Difficulty.MEDIUM,
        "description": (
            "Given a list of integers, find the maximum element."
        ),
        "input_description": (
            "The first line contains n. "
            "The second line contains n integers."
        ),
        "output_description": "Print the maximum element.",
        "constraints": "1 <= n <= 1000",
        "example_input": "5\n3 9 2 7 4",
        "example_output": "9",
        "tests": [
            ("5\n3 9 2 7 4", "9", False),
            ("3\n-8 -2 -5", "-2", True),
            ("1\n42", "42", True),
            ("4\n5 5 5 5", "5", True),
        ],
    },
    {
        "category": "Loops",
        "title": "Fibonacci Number",
        "difficulty": Problem.Difficulty.MEDIUM,
        "description": (
            "Given a non-negative integer n, print the nth Fibonacci number. "
            "The sequence starts with F(0) = 0 and F(1) = 1."
        ),
        "input_description": "A single non-negative integer n.",
        "output_description": "Print F(n).",
        "constraints": "0 <= n <= 30",
        "example_input": "6",
        "example_output": "8",
        "tests": [
            ("6", "8", False),
            ("0", "0", True),
            ("1", "1", True),
            ("10", "55", True),
        ],
    },
]


class Command(BaseCommand):
    help = "Populate the database with sample programming problems."

    @transaction.atomic
    def handle(self, *args, **options):
        created_problems = 0
        updated_problems = 0
        created_test_cases = 0

        categories = {
            "Python Basics": "Fundamental Python programming concepts.",
            "Conditions": "Conditional statements and decision making.",
            "Loops": "Iteration and repetitive operations.",
            "Lists and Dictionaries": "Working with Python collections.",
        }

        category_objects = {}

        for name, description in categories.items():
            category, _ = Category.objects.get_or_create(
                name=name,
                defaults={"description": description},
            )
            category_objects[name] = category

        for data in PROBLEMS:
            problem, created = Problem.objects.update_or_create(
                title=data["title"],
                defaults={
                    "category": category_objects[data["category"]],
                    "difficulty": data["difficulty"],
                    "description": data["description"],
                    "input_description": data["input_description"],
                    "output_description": data["output_description"],
                    "constraints": data["constraints"],
                    "example_input": data["example_input"],
                    "example_output": data["example_output"],
                    "is_published": True,
                },
            )

            if created:
                created_problems += 1
            else:
                updated_problems += 1

            for index, (input_data, expected_output, is_hidden) in enumerate(
                data["tests"],
                start=1,
            ):
                _, test_created = TestCase.objects.update_or_create(
                    problem=problem,
                    order=index,
                    defaults={
                        "input_data": input_data,
                        "expected_output": expected_output,
                        "is_hidden": is_hidden,
                    },
                )

                if test_created:
                    created_test_cases += 1

        self.stdout.write(
            self.style.SUCCESS(
                "Sample problems successfully processed."
            )
        )
        self.stdout.write(f"New problems: {created_problems}")
        self.stdout.write(f"Updated problems: {updated_problems}")
        self.stdout.write(f"New test cases: {created_test_cases}")
        self.stdout.write(
            f"Total sample problems: {len(PROBLEMS)}"
        )

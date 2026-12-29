"""Place an organization in one of the three stages of data maturity, and say what to build next."""

import sys
import tomllib

STAGES = [(7, "Starting"), (14, "Scaling"), (20, "Leading")]

with open(sys.argv[1], "rb") as file:
    company = tomllib.load(file)

questions = company["question"]
points = sum(question["answer"] for question in questions)
stage = next(name for top, name in STAGES if points <= top)

print(f"{company['name']}: {points} of {2 * len(questions)} points. Stage: {stage}\n")

for area in dict.fromkeys(question["area"] for question in questions):
    answers = [question["answer"] for question in questions if question["area"] == area]
    print(f"  {area:<10} {'#' * sum(answers):.<{2 * len(answers)}}")

# The questions are in the order in which they should be fixed, and sorted() keeps it
print("\nBuild next:")
for number, question in enumerate(sorted(questions, key=lambda question: question["answer"])[:3], start=1):
    print(f"  {number}. {question['next']}")

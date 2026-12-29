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

# The lowest answers go first. The questions are in the order in which they should be fixed, and
# sorted() keeps it between two that have the same answer
open_questions = [question for question in questions if question["answer"] < 2]
print("\nBuild next:" if open_questions else "\nNothing left on this list")
for number, question in enumerate(sorted(open_questions, key=lambda question: question["answer"])[:3], start=1):
    print(f"  {number}. {question['next'][question['answer']]}")

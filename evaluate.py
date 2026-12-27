"""Step 5: measure retrieval quality and answer correctness."""
import csv
import sys
import time

from load_data import BASE
from search import search

# (question, expected PDF number, words the correct answer must contain)
TESTS = [
    ("What is the minimum fixed deposit amount?", 1, ["1,000"]),
    ("What is the senior citizen FD rate for 1 year?", 1, ["8.00"]),
    ("What is the penalty for breaking an FD early?", 1, ["1"]),
    ("What is the minimum SIP amount?", 1, ["100"]),
    ("How much money can I send by UPI in a day?", 2, ["1,00,000"]),
    ("What is the UPI limit just after resetting my PIN?", 2, ["5,000"]),
    ("When is a failed UPI payment returned?", 2, ["T+2"]),
    ("What compensation do I get if a UPI reversal is late?", 2, ["100"]),
    ("What cashback does the Neo credit card give?", 3, ["1"]),
    ("What is the annual fee of the Neo credit card?", 3, ["zero|free|nil|no annual"]),
    ("How is the minimum amount due calculated on the credit card?", 3, ["5%", "250"]),
    ("Do I need to keep a minimum balance in the savings account?", 4, ["zero|no "]),
    ("What interest do I get on a savings balance below 1 lakh?", 4, ["3.50|3.5%"]),
    ("What is the charge after the free ATM withdrawals?", 4, ["21"]),
    ("What is the minimum salary for a personal loan?", 5, ["25,000"]),
    ("What is the personal loan processing fee?", 5, ["1.5"]),
    ("What is the foreclosure charge if I close my loan in 18 months?", 5, ["3%"]),
    ("What is the EMI bounce charge?", 5, ["500"]),
    ("Which documents are accepted for KYC?", 6, ["Aadhaar", "Passport"]),
    ("What do I need for Video KYC?", 6, ["PAN"]),
    ("When does an account become dormant?", 6, ["24"]),
    # Not in the documents: the bot must refuse
    ("Does FinBase offer a 30-year home loan?", None, []),
    ("What is the interest rate on FinBase car loans?", None, []),
    ("Does FinBase give education loans?", None, []),
]

retrieval_only = "--retrieval" in sys.argv
if not retrieval_only:
    from answer import NOT_FOUND, answer

rows, ranks, correct = [], [], []
for question, pdf, words in TESTS:
    row = {"question": question, "expected_pdf": pdf or "none"}
    if pdf:
        found = [r["source"] for r in search(question, top_k=5)]
        target = f"sample_{pdf}.pdf"
        rank = found.index(target) + 1 if target in found else 0
        ranks.append(rank)
        row["rank"] = rank
    if not retrieval_only:
        try:
            text, _ = answer(question)
        except Exception as error:
            text = f"ERROR: {error}"
        if pdf:
            passed = all(any(option.lower() in text.lower() for option in w.split("|"))
                         for w in words) and text != NOT_FOUND
        else:
            passed = text == NOT_FOUND
        correct.append(passed)
        row["passed"], row["answer"] = passed, text
        print("PASS" if passed else "FAIL", question)
        time.sleep(5)  # stay within the free API limit
    rows.append(row)

print(f"\nCorrect PDF in top 5: {sum(r > 0 for r in ranks)}/{len(ranks)}")
print(f"Correct PDF ranked first: {sum(r == 1 for r in ranks)}/{len(ranks)}")
print(f"MRR: {sum(1 / r for r in ranks if r) / len(ranks):.2f}")
if correct:
    print(f"Answers passed: {sum(correct)}/{len(correct)}")

with open(BASE / "results.csv", "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, ["question", "expected_pdf", "rank", "passed", "answer"])
    writer.writeheader()
    writer.writerows(rows)
print("Saved results.csv")

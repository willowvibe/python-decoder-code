"""How much of the exam was already in the practice text? overlap.py code.txt (lines longer than 30 characters)"""
import json
import sys

text = open(sys.argv[1]).read()
split = int(len(text) * 0.9)
seen = {line.strip() for line in text[:split].split("\n")}
exam = [line.strip() for line in text[split:].split("\n") if len(line.strip()) > 30]
print(json.dumps({"exam_lines_over_30_chars": len(exam), "also_in_practice_percent": round(100 * sum(line in seen for line in exam) / len(exam), 1)}))

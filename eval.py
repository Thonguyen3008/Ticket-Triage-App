"""Đo độ chính xác của bộ phân loại trên eval_data.json. Chạy: python eval.py"""
import json
from collections import Counter

from main import classify

with open("eval_data.json", encoding="utf-8") as f:
    data = json.load(f)

cat_ok = urg_ok = 0
errors = []
per_cat = Counter()
per_cat_ok = Counter()
for item in data:
    pred = classify(item["text"])
    c = pred.category == item["category"]
    u = pred.urgency == item["urgency"]
    cat_ok += c
    urg_ok += u
    per_cat[item["category"]] += 1
    per_cat_ok[item["category"]] += c
    if not (c and u):
        errors.append((item["text"], item["category"], pred.category, item["urgency"], pred.urgency))

n = len(data)
print(f"Category accuracy: {cat_ok}/{n} = {cat_ok / n:.0%}")
print(f"Urgency accuracy:  {urg_ok}/{n} = {urg_ok / n:.0%}")
for cat in per_cat:
    print(f"  {cat}: {per_cat_ok[cat]}/{per_cat[cat]}")
print(f"\nSai {len(errors)} mẫu:")
for text, ec, pc, eu, pu in errors:
    print(f"- {text[:70]}...\n    category: {ec} -> {pc} | urgency: {eu} -> {pu}")

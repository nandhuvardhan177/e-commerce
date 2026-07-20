import csv
import os

csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'apparel.csv')
print(f"CSV path: {csv_path}")
print(f"Path exists: {os.path.exists(csv_path)}")

if os.path.exists(csv_path):
    with open(csv_path, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        print("Headers:", reader.fieldnames)
        rows = list(reader)
        print(f"Number of rows: {len(rows)}")
        if len(rows) > 0:
            print("First row:", rows[0])


import csv
import os

csv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'apparel.csv')
product_data = {}

with open(csv_path, newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        handle = row['Handle']
        if handle not in product_data:
            product_data[handle] = {
                'title': row['Title'],
                'option1_name': row['Option1 Name'],
                'option1_values': set(),
                'row_count': 0
            }
        product_data[handle]['row_count'] += 1
        if row['Option1 Value']:
            product_data[handle]['option1_values'].add(row['Option1 Value'])

print("Apparel CSV analysis:")
print("="*50)
for h, data in product_data.items():
    print(f"Handle: {h}")
    print(f"  Title: {data['title']}")
    print(f"  Option1 Name: {data['option1_name']}")
    print(f"  Option1 Values: {sorted(data['option1_values'])}")
    print(f"  Number of rows: {data['row_count']}")
    print()

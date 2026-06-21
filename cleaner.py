import csv
import re

def clean_csv(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        rows = list(reader)

    out_lines = ['text,category']

    for row in rows[1:]:
        if len(row) < 2:
            continue
        text = row[0]
        text = text.replace('\n', ' ')
        text = re.sub(r' {2,}', ' ', text)
        text = text.strip()
        category = row[1]
        out_lines.append(f'"{text}",{category}')

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out_lines) + '\n')

clean_csv('data.csv', 'cleaned.csv')

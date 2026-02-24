import csv
import os

TRIALS_FOLDER = "trials"
OUTPUT_FOLDER = "trials/cleaned"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

csv_files = [f for f in os.listdir(TRIALS_FOLDER) if f.lower().endswith(".csv")]

required_columns = [
    "frame_no",
    "timestamp",
    "position_px_x-hotpink",
    "position_px_y-hotpink"
]

for file_name in csv_files:
    input_path = os.path.join(TRIALS_FOLDER, file_name)
    output_path = os.path.join(OUTPUT_FOLDER, f"cleaned_{file_name}")

    with open(input_path, "r", newline="") as infile:
        reader = csv.DictReader(infile)
        header = reader.fieldnames

        filtered_rows = []
        for row in reader:
            if all(row[col] and row[col].strip() != "" for col in required_columns):
                filtered_rows.append(row)

    with open(output_path, "w", newline="") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=header)
        writer.writeheader()
        writer.writerows(filtered_rows)

    print(f"{file_name}: kept {len(filtered_rows)} valid rows")

print("\nAll files cleaned correctly.")

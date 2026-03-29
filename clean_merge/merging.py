import json, os, csv
from collections import Counter

# ---------------- MERGE JSON FILES ----------------
merged = []

for file_name in os.listdir("."):
    if file_name.endswith(".json") and file_name != "merged.json":
        with open(file_name, "r", encoding="utf-8") as f:
            try:
                data = json.load(f)

                if isinstance(data, list):
                    merged.extend(data)
                elif isinstance(data, dict):
                    merged.append(data)

            except Exception as e:
                print(f"Error in {file_name}: {e}")

# Save merged output
with open("merged.json", "w", encoding="utf-8") as f:
    json.dump(merged, f, ensure_ascii=False, indent=4)

print(f"Merged {len(merged)} records into merged.json")






with open("merged.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# Remove "pk" key from each record
cleaned_data = []
for item in data:
    if isinstance(item, dict):
        item.pop("pk", None)  # safely remove "pk" if it exists
    cleaned_data.append(item)

# Save cleaned data
with open("clean.json", "w", encoding="utf-8") as f:
    json.dump(cleaned_data, f, ensure_ascii=False, indent=4)

print(f"Saved {len(cleaned_data)} records into clean.json")
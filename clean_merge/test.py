# import json

# # Load data
# with open('spain_data.json', 'r', encoding='utf-8') as f:
#     data = json.load(f)

# results = []

# def find_keyword(record):
#     academic = record.get("academic", [])
#     professional_status = record.get("professional_status", [])

#     text = (json.dumps(academic, ensure_ascii=False) + " " +
#         json.dumps(professional_status, ensure_ascii=False)).lower()
    
    

#     # if "oncología" in text or "oncologia" in text or "oncolo" in text:
#     #     return True   
    

#     # if "radioter"in text or "radioterapia" in text or "radioterápica" in text:
#     #     return True

#     if "hematol" in text:
#         return True
    
#     return None


# for block in data:
#     match = find_keyword(block)
    
#     if match:
#         results.append(block)

# with open("output.json", "w", encoding="utf-8") as f:
#     json.dump(results, f, indent=4, ensure_ascii=False)

# print(f"Saved {len(results)} matches")




import json


with open('hematologia_hcp.json') as f:
    data = json.load(f)
 
# Find the length
print(f'hematology records: {len(data)}')
 

with open('oncology_hcps.json') as f:
    data = json.load(f)
 
# Find the length
print(f'oncology records: {len(data)}')
 

with open('radioterapia_hcp.json') as f:
    data = json.load(f)
 
# Find the length
print(f'radioterapia_hcp records: {len(data)}')
 

df[academic_uni_degree]= df[academic][title]
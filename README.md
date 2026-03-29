
## Project Structure

```
.
├── id_extraction/          # Go module — ID extraction logic
│   ├── go.mod
│   ├── go.sum
│   └── ...
├── clean_merge/
│   └── merge.py            # Merges all 25 chunk JSON files
├── input_data/             # Raw input files (JSON/CSV ignored in git)
├── output_data/            # Processed output files (JSON/CSV ignored in git)
├── main.py                 # Main extraction pipeline
├── requirements.txt        # Python dependencies
└── README.md
```

---

## Setup & Installation

### Step 1 — Set up the Go module

```bash
cd id_extraction
go mod tidy
go run main.go   
cd ..
```
now you have all hcp ids 
> `go mod tidy` downloads and prunes all Go dependencies declared in `go.mod` / `go.sum`.

---

### Step 2 — Create a Python virtual environment

```bash
python3 -m venv venv
```

---

### Step 3 — Activate the virtual environment

**Linux / macOS:**
```bash
source venv/bin/activate
```

**Windows:**
```bash
venv\Scripts\activate
```

> Your terminal prompt will change to show `(venv)` when the environment is active.

---

### Step 4 — Install Python dependencies

```bash
pip install -r requirements.txt
```

---

## Running the Pipeline

### Step 5 — Run the extraction

```bash
python3 main.py
```

This will:
- Connect to the HCP data source
- Extract all HCP details in parallel chunks
- Write **25 output files**: `chunk_1.json` through `chunk_25.json`

>  **Wait for all 25 chunk files to be created before proceeding to the merge step.**

---

### Step 6 — Merge all chunks

```bash
python3 run clean_merge/merge.py
```

Reads all 25 chunk files, cleans and deduplicates records, and writes the final merged dataset.

---

## ⚡ Quick Start (Full Command Sequence)

```bash
# 1. Go module setup
cd id_extraction
go mod tidy
go run main.go
cd ..

# 2. Python environment setup
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 3. Run extraction — produces chunk_1.json … chunk_25.json
python3 main.py

# 4. Merge all chunks into final dataset
python3 run clean_merge/merge.py
```

---

## Output Files

| File(s) | Description |
|---------|-------------|
| `chunk_1.json` … `chunk_25.json` | Raw HCP data chunks produced by `main.py` |
| `clean_merge/merged_output.json` | Final merged and cleaned HCP dataset |

---

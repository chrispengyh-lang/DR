1. Create a virtual environment (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```

2. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the pipeline by passing the path to the `.7z` archive:

```bash
python main.py "C:\path\to\your\archive.7z"
```

The script will output two files in the same directory as the archive:
1. `[Archive Name] Prodid check.csv`
2. `[Archive Name] Validation Data.csv`

# Data & Media CLI Extractor Engine

A Python-based command-line interface (CLI) tool designed to process Excel data and extract metadata from media files (Images, Videos, and Audio).

## What This Project Does

The project has two main features:

1. **Excel/CSV Data Processing (`excel` mode):**
   - Reads an Excel file and automatically calculates summary statistics (Min, Max, Mean, Standard Deviation, and Count) for all numeric columns.
   - Allows you to generate and save graphs (Line, Bar, Area, or Pie charts) based on the data directly from the terminal.

2. **Media Metadata Extraction (`media` mode):**
   - Analyzes images to extract format, resolution, color mode, and other EXIF/Image properties.
   - Analyzes video and audio files to extract deep information about individual tracks (video codec, frame rate, audio bitrate, duration, etc.).
   - Can export the extracted metadata into beautifully formatted **PDF reports** or raw **JSON files**.

---

## How to Set Up the Project

### 1. Prerequisites
Ensure you have Python installed on your system.

### 2. Activate the Virtual Environment
To keep dependencies isolated, activate the included virtual environment. Run this command in your terminal (PowerShell):
```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies
If you haven't already, install the required packages listed in `requirements.txt`:
```powershell
pip install -r requirements.txt
```

---

## How to Run the Project

You can run the tool in two ways: **Interactive Mode** or using **Command-Line Arguments**.

### Option 1: Interactive Mode
Simply run the script. It will guide you step-by-step through menus to select what you want to do.

```powershell
python cli.py
```
*It will ask you whether you want to process Excel data or Media files, and then prompt you for the file path.*

### Option 2: Command-Line Arguments
If you know exactly what you want to do, you can pass arguments directly to the script to skip the initial menus.

**To Process an Excel File:**
```powershell
python cli.py --type excel --file sample_graph_data.xlsx
```
*It will process the data and ask if you want to generate a graph.*

**To Extract Media Metadata:**
```powershell
python cli.py --type media --file "path\to\your\image_or_video.mp4"
```
*It will display the metadata and ask if you want to export it as a JSON or PDF file.*

---

## Example Workflow

1. Run `python cli.py --type excel --file sample_graph_data.xlsx`
2. View the summary statistics printed in your terminal.
3. Type `y` when asked if you want to generate a graph.
4. Hit Enter to accept the default X and Y axis columns.
5. Type `bar` to generate a bar chart.
6. A new image file (e.g., `sample_graph_data.xlsx_bar_graph.png`) will be saved in your folder!

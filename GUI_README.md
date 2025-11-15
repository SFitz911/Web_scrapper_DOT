# SAFER Scraper GUI

A modern, dark-themed graphical user interface for searching the DOT SAFER (Safety and Fitness Electronic Records) database.

## Features

- 🔍 **Company Search**: Search for companies by name
- ⏱️ **Timer**: Real-time timer showing how long each search takes
- 📋 **Results Display**: View all search results in a scrollable table
- 📊 **Detailed Company Information**: Click on any result to view full company details
- 🎨 **Dark Theme**: Modern, easy-on-the-eyes dark theme
- 🚀 **Multi-threaded**: Search operations run in background threads, keeping the UI responsive

## Requirements

- Python 3.5+
- tkinter (usually included with Python)
- python-safer package (installed via `pip install -e .`)
- Dependencies: lxml, requests, python-dateutil

## Usage

### Running the GUI

**Windows:**
```bash
python safer_gui.py
```
or double-click `run_gui.bat`

**Linux/Mac:**
```bash
python3 safer_gui.py
```

### How to Use

1. **Search for a Company**:
   - Enter a company name in the search field
   - Click the "🔍 Search" button or press Enter
   - The timer will start and show the elapsed time

2. **View Results**:
   - All matching companies will appear in the results table
   - Each result shows: Company Name, USDOT Number, and Location

3. **View Company Details**:
   - Click on any company in the results table
   - Detailed information will appear in the right pane, including:
     - Basic information (name, address, phone)
     - Operations (carrier operation, cargo carried)
     - Safety ratings and inspections
     - Crash data
     - And much more!

## GUI Layout

- **Top Section**: Search bar and timer
- **Left Pane**: Search results table
- **Right Pane**: Detailed company information

## Notes

- The SAFER website can be slow and unreliable
- Searches may take several seconds to complete
- Some companies may not have complete information available
- The timer shows the total time taken for the search operation

## Troubleshooting

- **GUI doesn't start**: Make sure Python and tkinter are installed
- **No results found**: Check your internet connection and try a different search term
- **Search hangs**: The SAFER website may be down or slow. Wait a bit and try again

## Keyboard Shortcuts

- **Enter**: Start search (when search field is focused)
- **Escape**: Close the application


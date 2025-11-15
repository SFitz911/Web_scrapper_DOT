# Logic Tree - python-safer

## Project Overview

python-safer is a Python package that provides an API wrapper and GUI application for scraping data from the Department of Transportation's Safety and Fitness Electronic Records System (SAFER).

## Project Structure

```
python-safer/
├── safer/                    # Core package
│   ├── __init__.py          # Package initialization
│   ├── api.py               # HTTP API calls to SAFER website
│   ├── crawler.py           # HTML parsing utilities
│   ├── exceptions.py        # Custom exceptions
│   ├── html.py              # HTML processing and data extraction
│   ├── results.py           # Data models (Company, SearchResult, SearchResultSet)
│   └── search.py            # Main CompanySnapshot client class
├── safer_gui.py             # GUI application (tkinter)
├── demo.py                  # Demo script
├── setup.py                 # Package setup configuration
├── requirements.txt         # Python dependencies
├── README.md                # Project documentation
├── LOGIC_TREE.md           # This file - project logic documentation
├── GUI_README.md           # GUI-specific documentation
├── LICENSE                  # MIT License
└── run_gui.bat             # Windows batch file to launch GUI
```

## Core Components

### 1. API Layer (`safer/api.py`)

**Purpose**: Handles HTTP requests to the SAFER website

**Key Functions**:
- `api_call_search(query)`: Search for companies by name
- `api_call_get_usdot(usdot)`: Get company by USDOT number
- `api_call_get_mcmx(mcmx)`: Get company by MC/MX number

**Flow**:
```
User Query → HTTP Request → SAFER Website → HTTP Response → HTML Content
```

### 2. HTML Parser (`safer/crawler.py`, `safer/html.py`)

**Purpose**: Parse HTML responses from SAFER website

**Key Functions**:
- `parse_html_to_tree(html_string)`: Convert HTML to lxml ElementTree
- `process_search_result_html(tree)`: Extract search results from HTML
- `process_company_snapshot(tree)`: Extract company details from HTML

**Flow**:
```
HTML Content → lxml Parser → ElementTree → XPath Queries → Structured Data
```

### 3. Data Models (`safer/results.py`)

**Purpose**: Represent scraped data as Python objects

**Classes**:
- `Company`: Represents a full company snapshot
  - Properties: legal_name, usdot, address, phone, drivers, power_units, etc.
  - Methods: `to_json()`, `to_dict()`, `open_url()`
  
- `SearchResult`: Represents a search result item
  - Properties: name, usdot, location
  - Methods: `get_company_snapshot()`
  
- `SearchResultSet`: Container for multiple search results
  - Properties: search_query, is_truncated
  - Methods: `__iter__()`, `__getitem__()`, `__len__()`

**Flow**:
```
Structured Data → Data Models → Python Objects → User Access
```

### 4. Client Interface (`safer/search.py`)

**Purpose**: Main API for interacting with SAFER database

**Class**: `CompanySnapshot`

**Key Methods**:
- `search(name)`: Search for companies by name
  - Returns: `SearchResultSet`
  - Flow: API Call → HTML Parse → Search Results
  
- `get_by_usdot_number(number)`: Get company by USDOT
  - Returns: `Company`
  - Flow: API Call → HTML Parse → Company Data
  
- `get_by_mc_mx_number(number)`: Get company by MC/MX number
  - Returns: `Company`
  - Flow: API Call → HTML Parse → Company Data

### 5. GUI Application (`safer_gui.py`)

**Purpose**: Graphical user interface for searching SAFER database

**Classes**:
- `GrayTheme`: Color scheme configuration
- `SAFERGUI`: Main GUI application class

**Key Components**:
- Search Interface: Input field and search button
- Timer: Real-time timer showing search duration
- Results Table: Treeview displaying search results
- Details Panel: Text area showing company details

**Flow**:
```
User Input → Search Thread → API Call → Results → UI Update
                ↓
           Timer Update (every second)
                ↓
           Display Results
                ↓
        User Selects Result
                ↓
        Load Company Details
```

## Data Flow

### Search Flow

```
1. User enters search term
   ↓
2. start_search() called
   ↓
3. Timer starts
   ↓
4. perform_search() runs in thread
   ↓
5. client.search() called
   ↓
6. api_call_search() makes HTTP request
   ↓
7. parse_html_to_tree() parses response
   ↓
8. process_search_result_html() extracts data
   ↓
9. SearchResultSet created
   ↓
10. update_results() updates UI
    ↓
11. Timer stops, final time displayed
    ↓
12. Results displayed in table
```

### Company Details Flow

```
1. User clicks on search result
   ↓
2. on_result_select() called
   ↓
3. load_company_details() called
   ↓
4. fetch_company_details() runs in thread
   ↓
5. search_result.get_company_snapshot() called
   ↓
6. api_call_get_usdot() makes HTTP request
   ↓
7. parse_html_to_tree() parses response
   ↓
8. process_company_snapshot() extracts data
   ↓
9. Company object created
   ↓
10. display_company_details() updates UI
    ↓
11. Company details displayed in text area
```

## Error Handling

### Exception Types

1. **CompanySnapshotNotFoundException**: Raised when company not found
   - Location: `safer/exceptions.py`
   - Triggered: When USDOT/MC/MX number doesn't exist

2. **SAFERUnreachableException**: Raised when SAFER website is down
   - Location: `safer/exceptions.py`
   - Triggered: When HTTP status code > 399

### Error Handling Flow

```
API Call → Check Status Code → If Error → Raise Exception → GUI Error Handler → Display Error Message
```

## Threading Model

### GUI Thread Safety

- Main Thread: UI updates only
- Worker Threads: API calls and data processing
- Communication: `root.after(0, callback)` for thread-safe UI updates

### Thread Flow

```
Main Thread (UI)
    ↓
User Action
    ↓
Worker Thread (API Call)
    ↓
root.after(0, update_ui)  # Thread-safe UI update
    ↓
Main Thread (UI Update)
```

## Dependencies

### Core Dependencies
- `requests`: HTTP requests
- `lxml`: HTML parsing
- `python-dateutil`: Date parsing

### GUI Dependencies
- `tkinter`: GUI framework (built-in)

## Key Features

### 1. Search Functionality
- Search by company name
- Search by USDOT number
- Search by MC/MX number
- Real-time timer
- Results display

### 2. Company Details
- Full company information
- Safety ratings
- Inspection data
- Crash data
- Operations information

### 3. GUI Features
- Modern gray theme
- Real-time timer
- Search results table
- Company details panel
- Error handling
- Multi-threaded operations

## Future Enhancements

1. Caching: Cache search results locally
2. Export: Export results to CSV/JSON
3. Batch Search: Search multiple companies at once
4. Filters: Filter results by location, status, etc.
5. History: Save search history
6. Tests: Unit tests and integration tests

## Notes

- The SAFER website can be slow and unreliable
- Results should be cached for production use
- The GUI uses threading to keep UI responsive
- All date/time objects are properly formatted
- Error handling is comprehensive throughout


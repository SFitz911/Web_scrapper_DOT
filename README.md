# python-safer

[![PyPI version](https://badge.fury.io/py/python-safer.svg)](https://badge.fury.io/py/python-safer)

A Python API wrapper and GUI application for fetching data from the [Department of Transportation's Safety and Fitness Electronic Records System (SAFER)](https://safer.fmcsa.dot.gov/CompanySnapshot.aspx).

## Features

- 🔍 **Search by Company Name**: Search for companies by name
- 🔢 **Search by USDOT Number**: Get company details by USDOT number
- 🔢 **Search by MC/MX Number**: Get company details by MC/MX number
- 🖥️ **GUI Application**: Modern graphical user interface with gray theme
- ⏱️ **Real-time Timer**: Track search duration with live timer
- 📊 **Detailed Company Information**: View full company snapshots with safety ratings, inspections, and crash data
- 🚀 **Multi-threaded**: Non-blocking operations with background threads
- 🎨 **Modern UI**: Clean, gray-themed GUI built with tkinter

## Installation

### Prerequisites

- Python 3.5 or higher
- [lxml](http://lxml.de) - the C bindings are needed as well. Just follow the installation instructions.

### Install using pip

```bash
pip install python-safer
```

### Install from source

```bash
git clone https://github.com/yourusername/python-safer.git
cd python-safer
pip install -e .
```

## Quick Start

### Command Line Usage

```python
from safer import CompanySnapshot

client = CompanySnapshot()

# Search by name
results = client.search('python')
for company in results:
    print(company)
```

```console
<SearchResult PYTHON CORPORATION (698887) from  Lacombe, LA>
<SearchResult PYTHON PRESSURE PUMPING LLC (2346443) from  Ada, OK>
<SearchResult PYTHON SERVICES LLC (918670) from  Brighton, CO>
```

```python
# Get company by USDOT number
company = client.get_by_usdot_number(698887)
print(company.legal_name)
```

```console
PYTHON CORPORATION
```

### GUI Application

Run the graphical user interface:

```bash
python safer_gui.py
```

Or on Windows, double-click `run_gui.bat`

## Usage

### Python API

#### Search by Name

```python
from safer import CompanySnapshot

client = CompanySnapshot()
results = client.search('python')

for result in results:
    print(f"{result.name} - USDOT: {result.usdot}")
    # Get full company snapshot
    company = result.get_company_snapshot()
    print(f"  Drivers: {company.drivers}")
    print(f"  Power Units: {company.power_units}")
```

#### Get by USDOT Number

```python
company = client.get_by_usdot_number(698887)
print(company.to_json())
```

#### Get by MC/MX Number

```python
company = client.get_by_mc_mx_number(123456)
print(company.legal_name)
```

### GUI Application

The GUI application provides a user-friendly interface for searching the SAFER database:

1. **Search**: Enter a company name and click "Search" or press Enter
2. **View Results**: Browse search results in the table
3. **View Details**: Click on any result to view detailed company information
4. **Timer**: Watch the real-time timer showing search duration

**Features**:
- Real-time timer showing search duration
- Results table with company name, USDOT, and location
- Detailed company information panel
- Modern gray theme
- Multi-threaded operations (non-blocking)

## Project Structure

```
python-safer/
├── safer/                    # Core package
│   ├── __init__.py          # Package initialization
│   ├── api.py               # HTTP API calls
│   ├── crawler.py           # HTML parsing utilities
│   ├── exceptions.py        # Custom exceptions
│   ├── html.py              # HTML processing
│   ├── results.py           # Data models
│   └── search.py            # Main client class
├── safer_gui.py             # GUI application
├── demo.py                  # Demo script
├── setup.py                 # Package setup
├── requirements.txt         # Dependencies
└── README.md                # This file
```

For detailed information about the project structure and logic, see [LOGIC_TREE.md](LOGIC_TREE.md).

## Dependencies

- `lxml`: HTML parsing
- `requests`: HTTP requests
- `python-dateutil`: Date parsing
- `tkinter`: GUI framework (built-in with Python)

## API Reference

### CompanySnapshot

Main client class for interacting with the SAFER database.

#### Methods

- `search(name)`: Search for companies by name
  - Returns: `SearchResultSet`
  - Raises: `SAFERUnreachableException` if website is down
  
- `get_by_usdot_number(number)`: Get company by USDOT number
  - Returns: `Company`
  - Raises: `CompanySnapshotNotFoundException` if not found
  
- `get_by_mc_mx_number(number)`: Get company by MC/MX number
  - Returns: `Company`
  - Raises: `CompanySnapshotNotFoundException` if not found

### Company

Represents a company snapshot with all available information.

#### Properties

- `legal_name`: Company legal name
- `usdot`: USDOT number
- `drivers`: Number of drivers
- `power_units`: Number of power units
- `phone_number`: Phone number
- `physical_address`: Physical address
- `mailing_address`: Mailing address
- `safety_rating`: Safety rating
- `united_states_inspections`: US inspection data
- `united_states_crashes`: US crash data
- And many more...

#### Methods

- `to_json()`: Convert to JSON string
- `to_dict()`: Convert to dictionary
- `open_url()`: Open company snapshot in browser

### SearchResult

Represents a search result item.

#### Properties

- `name`: Company name
- `usdot`: USDOT number
- `location`: Company location

#### Methods

- `get_company_snapshot()`: Get full company snapshot

### SearchResultSet

Container for multiple search results.

#### Properties

- `search_query`: Original search query
- `is_truncated`: Whether results were truncated

## Examples

### Basic Search

```python
from safer import CompanySnapshot

client = CompanySnapshot()
results = client.search('python')

print(f"Found {len(results)} results")
for result in results:
    print(f"{result.name} - {result.usdot}")
```

### Get Company Details

```python
company = client.get_by_usdot_number(698887)

print(f"Company: {company.legal_name}")
print(f"USDOT: {company.usdot}")
print(f"Drivers: {company.drivers}")
print(f"Power Units: {company.power_units}")
print(f"Phone: {company.phone_number}")
print(f"Address: {company.physical_address}")
```

### Export to JSON

```python
company = client.get_by_usdot_number(698887)
json_data = company.to_json()
print(json_data)
```

### Open in Browser

```python
company = client.get_by_usdot_number(698887)
company.open_url()  # Opens company snapshot in default browser
```

## Important Notes

⚠️ **Warning**: The SAFER website can be slow and unreliable. It's highly recommended to cache all results for production use.

⚠️ **Performance**: Searches may take several seconds to complete. The GUI uses multi-threading to keep the interface responsive.

⚠️ **Rate Limiting**: Be respectful of the SAFER website. Don't make excessive requests.

## Error Handling

### Exceptions

- `CompanySnapshotNotFoundException`: Raised when a company is not found
- `SAFERUnreachableException`: Raised when the SAFER website is unreachable

### Example

```python
from safer import CompanySnapshot
from safer.exceptions import CompanySnapshotNotFoundException, SAFERUnreachableException

client = CompanySnapshot()

try:
    company = client.get_by_usdot_number(123456)
except CompanySnapshotNotFoundException:
    print("Company not found")
except SAFERUnreachableException:
    print("SAFER website is unreachable")
```

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Author

**Arthur Tyukayev**
- Email: arthurtyukayev@gmail.com
- GitHub: [@arthurtyukayev](https://github.com/arthurtyukayev)

## Acknowledgments

- Department of Transportation for providing the SAFER database
- All contributors who have helped improve this project

## Changelog

### Version 2.0
- Added GUI application
- Improved error handling
- Enhanced documentation
- Added timer functionality
- Modern gray theme for GUI

## Support

If you encounter any issues or have questions, please open an issue on GitHub.

## Related Projects

- [SAFER Website](https://safer.fmcsa.dot.gov/CompanySnapshot.aspx)
- [FMCSA](https://www.fmcsa.dot.gov/)

---

**Note**: This project is not affiliated with or endorsed by the Department of Transportation or FMCSA.

# PDF Library Manager

A comprehensive desktop application for managing large PDF libraries with scanning, searching, categorization, and organization features.

![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

## Features

✅ **Recursive Folder Scanning** - Scan folders with 1000+ PDFs including all subfolders  
✅ **One-Click Library Creation** - Build searchable database with single button click  
✅ **Organized Table View** - Display all PDFs in clean, sortable table format  
✅ **Instant Search** - Real-time filtering by filename or path  
✅ **Double-Click to Open** - Launch PDFs directly from the application  
✅ **File Metadata** - Shows file size, date added, category, and page count  
✅ **Offline Operation** - Works completely offline with local SQLite database  
✅ **Automatic Duplicate Detection** - Skips duplicates using file hash comparison  
✅ **Export Functionality** - Export library list to text file  
✅ **Category Management** - Auto-categorize by folder structure or set manually  
✅ **Context Menu** - Right-click for quick actions  

## Screenshots

### Main Interface
```
┌─────────────────────────────────────────────────────────────────────────┐
│  Scan Folder: [/path/to/pdfs          ] [Browse] [Scan Library]        │
│  Search:      [                        ]          [Export] [Clear DB]   │
│  Status: Ready                                              PDFs: 1,234 │
│  Category: [All ▼]  [Set Category]                                     │
├─────────────────────────────────────────────────────────────────────────┤
│ ID │ Filename          │ Size    │ Date Added         │ Category │ Path│
├────┼───────────────────┼─────────┼────────────────────┼──────────┼─────┤
│ 1  │ document.pdf      │ 2.3 MB  │ 2026-05-16 10:30  │ Work     │ ... │
│ 2  │ manual.pdf        │ 5.1 MB  │ 2026-05-16 10:29  │ Manuals  │ ... │
│ 3  │ report_2026.pdf   │ 1.8 MB  │ 2026-05-16 10:28  │ Reports  │ ... │
└─────────────────────────────────────────────────────────────────────────┘
```

## Installation

### Prerequisites
- Python 3.7 or higher
- tkinter (usually included with Python)
- Operating System: Windows, macOS, or Linux

### Setup Instructions

1. **Clone or download** the repository:
```bash
git clone https://github.com/yourusername/pdf-library-manager.git
cd pdf-library-manager
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Run the application**:
```bash
python pdf_library_manager.py
```

### Alternative: Single File Installation

If you just downloaded `pdf_library_manager.py`, you can install dependencies directly:

```bash
pip install pypdf
python pdf_library_manager.py
```

## Usage Guide

### 1. Scanning Your PDF Library

1. Click **Browse** and select the root folder containing your PDFs
2. Click **Scan Library** to start the scan
3. The application will:
   - Recursively scan all subdirectories
   - Calculate file hashes to detect duplicates
   - Auto-categorize PDFs based on folder structure
   - Extract page counts (if possible)
   - Add all new PDFs to the database

**Example folder structure:**
```
/MyPDFs/
  ├── Work/
  │   ├── reports/
  │   │   └── Q1_report.pdf    → Category: "Work"
  │   └── proposals/
  │       └── project_A.pdf    → Category: "Work"
  ├── Personal/
  │   └── taxes_2025.pdf       → Category: "Personal"
  └── manuals.pdf              → Category: "Uncategorized"
```

### 2. Searching Your Library

- **Instant Search**: Type in the search box to filter results in real-time
- **Search by**: Filename or full file path
- **Category Filter**: Use dropdown to filter by category
- **Combine filters**: Use both search and category filter together

### 3. Opening PDFs

**Three ways to open:**
1. **Double-click** any row in the table
2. **Right-click** → Select "Open PDF"
3. **Select and press Enter** (on some systems)

The PDF will open in your system's default PDF viewer.

### 4. Managing Categories

**Auto-categorization:**
- PDFs are automatically categorized based on their parent folder name
- Example: `/Documents/Work/report.pdf` → Category: "Work"

**Manual categorization:**
1. Select one or more PDFs in the table
2. Click **Set Category**
3. Enter category name
4. Click **Save**

### 5. Exporting Your Library

1. Click **Export List**
2. Choose save location and filename
3. The exported text file includes:
   - Total PDF count
   - Export date/time
   - Full details of each PDF (name, size, date, category, path)

**Export format example:**
```
PDF LIBRARY EXPORT
================================================================================

Total PDFs: 1234
Export Date: 2026-05-16 14:30:00

================================================================================

Filename: annual_report_2025.pdf
Size: 2.3 MB
Date Added: 2026-05-16 10:30:45
Category: Work
Path: /Users/john/Documents/Work/Reports/annual_report_2025.pdf
--------------------------------------------------------------------------------
```

### 6. Managing the Database

**Clear Database:**
- Removes all entries from the library
- **Does NOT delete actual PDF files**
- Useful for starting fresh or removing broken links

**Delete Entry:**
- Right-click on a PDF → "Delete from Library"
- Removes from database only
- PDF file remains on disk

## Database Details

### Storage Location
- **Database file**: `pdf_library.db` (created in application directory)
- **Type**: SQLite database
- **Portable**: Can be backed up/moved as a single file

### Schema
```sql
CREATE TABLE pdfs (
    id INTEGER PRIMARY KEY,
    filepath TEXT UNIQUE NOT NULL,
    filename TEXT NOT NULL,
    file_size INTEGER NOT NULL,
    date_added TEXT NOT NULL,
    category TEXT DEFAULT 'Uncategorized',
    file_hash TEXT NOT NULL,
    page_count INTEGER DEFAULT 0
)
```

### Duplicate Detection
- **Method**: MD5 hash of file content
- **Comparison**: Both filepath and file hash
- **Result**: Duplicates are automatically skipped during scan
- **Note**: Renamed or moved files are detected as duplicates

## Performance

### Tested With
- ✅ 1,000+ PDFs: Instant response
- ✅ 5,000+ PDFs: Very fast
- ✅ 10,000+ PDFs: Still responsive
- ✅ Large files: Handles multi-GB PDFs

### Optimization Features
- Multi-threaded scanning (doesn't freeze UI)
- Indexed database for fast searches
- Chunked file reading for hash calculation
- Lazy loading of page counts

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| **Ctrl+F** | Focus search box (future) |
| **Enter** | Open selected PDF |
| **Delete** | Delete selected entry |
| **F5** | Refresh library (future) |

## Troubleshooting

### PDFs Not Showing After Scan
- Check folder path is correct
- Ensure files have `.pdf` extension
- Look for errors in console/terminal
- Try clearing database and rescanning

### "File Not Found" When Opening PDF
- File may have been moved or deleted
- Right-click → "Delete from Library" to remove broken entry
- Rescan the folder to update paths

### Slow Performance
- **Large library (10,000+ PDFs)**: Expected, but should still be usable
- **Network drives**: Scanning network drives is slower
- **Antivirus**: May slow down file hash calculation

### Page Count Shows 0
- Some PDFs are encrypted or malformed
- Page count is optional and won't affect other features
- Still searchable and openable

## Advanced Features

### Context Menu Options
Right-click any PDF entry:
- **Open PDF** - Launch in default viewer
- **Open Folder** - Open containing folder
- **Delete from Library** - Remove entry (file stays on disk)

### Multi-Selection
- **Select multiple PDFs**: Ctrl+Click (Windows/Linux) or Cmd+Click (Mac)
- **Select range**: Shift+Click
- **Bulk categorize**: Select multiple → Set Category

## System Requirements

### Minimum
- Python 3.7+
- 100 MB RAM
- Any OS with Python support

### Recommended
- Python 3.9+
- 500 MB RAM (for large libraries)
- SSD for faster scanning

## File Structure
```
pdf-library-manager/
├── pdf_library_manager.py   # Main application
├── requirements.txt          # Python dependencies
├── README.md                 # This file
└── pdf_library.db           # Database (created on first run)
```

## Future Enhancements (Planned)

- [ ] PDF preview panel
- [ ] Tag support (multiple tags per PDF)
- [ ] Advanced search (by date range, size range)
- [ ] Bookmark favorite PDFs
- [ ] Recent PDFs list
- [ ] Dark mode theme
- [ ] PDF merge/split from UI
- [ ] OCR support for scanned PDFs
- [ ] Cloud sync option

## Platform-Specific Notes

### Windows
- Uses `os.startfile()` to open PDFs
- Tested on Windows 10/11

### macOS
- Uses `open` command
- Tested on macOS 12+

### Linux
- Uses `xdg-open` command
- Requires default PDF viewer configured
- Tested on Ubuntu 20.04+

## License

MIT License - Feel free to use, modify, and distribute

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request

## Support

For issues or questions:
- Open an issue on GitHub
- Email: support@example.com

## Changelog

### Version 1.0.0 (2026-05-16)
- Initial release
- Core features: scan, search, categorize, export
- SQLite database with duplicate detection
- Cross-platform support (Windows, macOS, Linux)

---

**Made with ❤️ for PDF organization enthusiasts**

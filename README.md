# Notes App 📝

A modern, feature-rich note-taking application built with Python and Tkinter.

## ✨ Features

- 📝 Create, edit, and delete notes with rich text support
- 🎯 Priority levels (High, Medium, Low, None)
- 🏷️ Tag-based organization and filtering
- 🔍 Full-text search across all notes
- 💾 Import/Export notes (JSON format)
- 🔄 Automatic backup system
- 📊 Statistics dashboard
- 🎨 Modern, clean UI with dark theme
- ⚙️ Fully customizable via environment variables

## 🚀 Installation

### Prerequisites

- Python 3.7 or higher
- tkinter (usually comes with Python)

### Install from source

```bash
# Clone the repository
git clone https://github.com/yourusername/notes-app.git
cd notes-app

# Install dependencies
pip install -r requirements.txt

# Install the package
pip install -e .
```

## 💻 Usage

### Run the application

```bash
# Method 1: Using the installed command
notes

# Method 2: Using Python module
python -m notes.main
```

## ⚙️ Configuration

The application is fully customizable through environment variables. Create a `.env` file in the project root to customize settings.

### Quick Start

```bash
# Copy the example configuration
cp .env.example .env

# Edit .env with your preferred settings
```

### Available Settings

**Application Settings**

- `APP_NAME` - Application title (default: "Notes")
- `APP_VERSION` - Version number (default: "1.0.0")

**Window Settings**

- `WINDOW_WIDTH` - Initial window width (default: 1400)
- `WINDOW_HEIGHT` - Initial window height (default: 800)
- `WINDOW_MIN_WIDTH` - Minimum window width (default: 1200)
- `WINDOW_MIN_HEIGHT` - Minimum window height (default: 700)

**Data Settings**

- `DATA_DIR` - Directory for storing notes (default: "data")
- `NOTES_FILE` - Notes filename (default: "notes.json")
- `CONFIG_FILE` - Config filename (default: "config.json")

**Backup Settings**

- `AUTO_BACKUP` - Enable automatic backups (default: true)
- `BACKUP_COUNT` - Number of backups to keep (default: 5)
- `BACKUP_INTERVAL` - Backup interval in seconds (default: 300)

**Editor Settings**

- `EDITOR_WORD_WRAP` - Enable word wrap (default: true)
- `EDITOR_FONT_SIZE` - Font size (default: 12)
- `EDITOR_AUTO_SAVE` - Enable auto-save (default: false)
- `EDITOR_AUTO_SAVE_INTERVAL` - Auto-save interval in seconds (default: 30)

**Search Settings**

- `SEARCH_CASE_SENSITIVE` - Case-sensitive search (default: false)
- `SEARCH_MIN_QUERY_LENGTH` - Minimum search query length (default: 2)

**UI Settings**

- `THEME` - UI theme: dark or light (default: "dark")
- `ACCENT_COLOR` - Accent color hex code (default: "#6366f1")

**Default Note Settings**

- `DEFAULT_PRIORITY` - Default priority for new notes (default: "medium")
- `DEFAULT_NOTE_TITLE` - Default title for new notes (default: "Untitled")
- `DEFAULT_TAGS` - Comma-separated default tags (default: "")

**Performance**

- `MAX_NOTES_DISPLAY` - Maximum notes to display (default: 1000)
- `ENABLE_SEARCH_HIGHLIGHTING` - Enable search result highlighting (default: true)

**Development**

- `DEBUG_MODE` - Enable debug mode (default: false)
- `SHOW_WORD_COUNT` - Show word count (default: true)
- `ENABLE_STATISTICS` - Enable statistics (default: true)
- `LOG_LEVEL` - Logging level: DEBUG, INFO, WARNING, ERROR, CRITICAL (default: "INFO")
- `LOG_FILE` - Log file path (default: "logs/app.log")
- `ENABLE_FILE_LOGGING` - Enable file logging (default: false)

### Example Configuration

```env
# Custom window size
WINDOW_WIDTH=1920
WINDOW_HEIGHT=1080

# Custom data directory
DATA_DIR=my_notes

# More frequent backups
BACKUP_COUNT=10
BACKUP_INTERVAL=60

# Larger font
EDITOR_FONT_SIZE=14

# Enable auto-save
EDITOR_AUTO_SAVE=true
EDITOR_AUTO_SAVE_INTERVAL=30
```

## ⌨️ Keyboard Shortcuts

The application supports comprehensive keyboard shortcuts for efficient navigation:

**File Operations**

- `Ctrl+N` - Create new note
- `Ctrl+S` - Save current note
- `Ctrl+D` - Delete current note
- `Ctrl+W` - Clear editor / new note

**Search**

- `Ctrl+F` - Focus search field
- `Esc` - Clear search and show all notes

**Import/Export**

- `Ctrl+I` - Import notes from JSON
- `Ctrl+E` - Export notes to JSON

## 🚀 Performance Features

- **Smart Caching** - Sorted lists and tags are cached for instant retrieval
- **Search Debouncing** - 300ms delay reduces unnecessary searches
- **Auto-Save** - Configurable auto-save prevents data loss
- **Efficient Indexing** - O(1) note lookup by ID

# Python Program Manager

[![Python Version](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/)
[![GUI](https://img.shields.io/badge/GUI-Tkinter-orange.svg)](https://docs.python.org/3/library/tkinter.html)
[![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey.svg)](https://github.com/afyonluoglu/Python-program-manager)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

A comprehensive desktop application for managing, organizing, editing, and analyzing Python programs, scripts, and projects with an intuitive graphical user interface.

---

## 🚀 Features

- **Program Organization**: Categorize, organize, and manage your Python scripts and project workspaces.
- **Advanced Python Editor**: Built-in syntax highlighting, autocomplete suggestions, line numbering, and direct execution capabilities.
- **Deep Code Analysis**: AST-based static code analysis, function/method structure parsing, and dependency mapping across entire project trees.
- **Python to Executable (.exe)**: One-click PyInstaller integration to convert Python scripts into standalone executable binaries.
- **Built-in Audio Player**: Integrated MP3 player with play/pause, seek slider, and background playback controls.
- **Markdown Viewer & Documentation**: Built-in rich Markdown viewer with clickable links and clean rendering.
- **Smart Archiving & Global Exclusion**: ZIP compression with customizable glob/regex exclusion patterns to create clean project backups without caches or virtual environments.
- **Execution History & Calendar Filter**: Track executed programs with timestamps and interactive date/calendar filtering.
- **Theme Management**: Multiple built-in dark and light themes with live switching and custom color palette support.
- **Context Menus & File Browser**: Right-click context menus for quick actions (edit, run, analyze, compress, favorite, rename, delete).
- **High DPI & Cross-Platform**: Optimized for modern high-resolution displays with Windows DPI-awareness and cross-platform Tkinter compatibility.

---

## 📸 Screenshots

### Main Screen
![Main Screen](screenshots/main_screen.png)

### Main Interface with Theme Management
![Theme Management](screenshots/tema_yonetimi.png)

### Built-in Python Editor
![Python Editor](screenshots/python_editor.png)

### Code Analysis Features
![Python Analysis](screenshots/python_analiz.png)

### Method Analysis Tool
![Method Analysis](screenshots/metod_analiz.png)

### Dependency Analysis
![Dependency Analysis](screenshots/dependency_analiz.png)

### History Manager
![History Manager](screenshots/history_manager.png)

### Context Menu Features
![Context Menu](screenshots/context_menu.png)

### Markdown Viewer
![Markdown Viewer](screenshots/markdown_viewer.png)

---

## 📋 Requirements

- Python 3.8 or higher
- Tkinter (standard with most Python installations)
- Additional lightweight dependencies listed in `requirements.txt`:
  - `tkcalendar>=1.6.1` (calendar date picker widget)
  - `pathlib2>=2.3.6` (for legacy Python compatibility)

---

## 🛠️ Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/afyonluoglu/Python-program-manager.git
   cd Python-program-manager
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## 🚀 Usage

### Running the Application

Launch the program using Python:
```bash
python pm_main.py
```

*On Windows, you can also double-click `main.bat` to launch the application instantly.*

### Basic Operations

1. **Launch the Application**: Run `python pm_main.py` or `main.bat`.
2. **Browse & Organize**: Navigate your drives and project folders via the left directory tree.
3. **Code Editing**: Right-click any `.py` file and select **Python Editöründe Aç** (`Ctrl + O` in editor).
4. **Code Analysis**: Perform AST method inspections and visualize project import dependencies.
5. **Convert to EXE**: Right-click a script to compile it into an `.exe` file via PyInstaller.
6. **Smart Compression**: Compress folders into ZIP archives while automatically filtering out `__pycache__`, `.git`, or custom exclusion patterns.
7. **Play Audio**: Open MP3 files to play background music or audio notes with integrated player controls.
8. **Theme Customization**: Select visual color themes from the Themes menu.

---

## 🔍 Key Features in Detail

### Global Exclusion List (Hariç Tutma Listesi)

The Global Exclusion List feature allows you to filter out unwanted files and folders from various operations throughout the application.

**Accessing Settings:**
- Navigate to **Settings > General Settings...** from the menu.
- Enter comma-separated patterns for files and folders to exclude.

**Supported Pattern Types:**

| Pattern | Description | Examples |
|---------|-------------|----------|
| `__pycache__` | Exact folder name match | Excludes all `__pycache__` directories |
| `*.pyc` | Wildcard file extension | Excludes all `.pyc` compiled files |
| `.git` | Hidden folder/file | Excludes `.git` version control directory |
| `dist\*.*` | Folder with all files | Excludes all files in `dist` folder |
| `*env\*.*` | Wildcard folder pattern | Excludes `venv`, `.env`, `myenv` etc. |
| `build` | Build output folder | Excludes build directories |
| `node_modules` | Node.js dependencies | Excludes npm package folders |

**Operations Affected by Exclusion List:**

1. **ZIP Compression:**
   - Excluded files and folders are automatically skipped during ZIP creation.
   - Calculates excluded file counts beforehand and creates clean, compact archive files.
2. **Folder Properties:**
   - Excluded items are excluded from total file counts, size calculations, and code line metrics.
3. **Search Results Highlighting:**
   - Files matching exclusion patterns are visually flagged with a distinct highlight color.

---

## 📁 Project Structure

```
Python_program_manager/
├── pm_main.py                 # Application entry point & DPI setup
├── main.bat                   # Windows quick launcher batch script
├── main.exe                   # Compiled standalone application binary
├── app_gui.py                 # Central coordinator GUI application class (App)
├── python_editor.py           # Full-featured built-in Python code editor
├── pm_editor_autocomplete.py  # Autocomplete & code suggestion engine
├── pm_editor_dialogs.py       # Editor search, replace, and goto-line dialogs
├── pm_editor_highlighter.py   # Regex-based Python syntax highlighting engine
├── python_analyzer.py         # Static code and project error analysis tool
├── metod_analiz.py            # AST-based class & method structure parser
├── pm_method_core.py          # Method analysis core routines & AST visitors
├── pm_method_dialogs.py       # Method analysis GUI dialogs & treeviews
├── pm_dependency_dialog.py    # Recursive import dependency graph dialog
├── pm_markdown_viewer.py      # Rich Markdown documentation viewer
├── pm_mp3_controller.py       # Embedded MP3 audio player controller
├── pm_context_menus.py        # File and folder right-click context menus
├── pm_aux_dialogs.py          # Auxiliary and helper dialogs
├── action_manager.py          # Archiving (ZIP) and PyInstaller EXE conversion manager
├── db_manager.py              # SQLite database manager (settings, history, themes)
├── file_browser.py            # Directory tree and file list navigator
├── execution_manager.py       # Script execution and process lifecycle manager
├── favorites_manager.py       # Favorite files and bookmarks manager
├── history_manager.py         # Execution history and calendar filtering
├── search_manager.py          # File name and text content search engine
├── theme_manager.py           # Multi-theme styling and color palette manager
├── ui_manager.py              # UI state and notification manager
├── ui_dialogs.py              # Search results and ZIP contents dialogs
├── ui_menus.py                # Base menu structures
├── custom_widgets.py          # Reusable custom Tkinter widgets (Tooltips, etc.)
├── exclusion_utils.py         # Global exclusion patterns and path filtering
├── icon_loader.py             # File extension icon loader
├── constants.py               # Constants, themes, and configuration definitions
├── utils.py                   # Formatting and general helper functions
├── pm_method_info.md          # Comprehensive method and architecture documentation
├── program_manager_data.db    # Local SQLite application database
├── requirements.txt           # Python dependency specifications
├── README.md                  # Project overview documentation
└── screenshots/               # Application UI screenshots
```

---

## 🔧 Configuration & Storage

The application uses a local SQLite database (`program_manager_data.db`) to store:
- User preferences and general settings
- Program execution history with event timestamps
- Theme definitions and active styling
- Window dimensions and layout geometry
- Saved favorites and bookmarks
- Folder-specific exclusion rules

---

## 🖥️ Platform Support

- **Windows**: Full native support with High-DPI awareness (`SetProcessDpiAwareness`).
- **macOS**: Fully compatible with Tkinter.
- **Linux**: Fully compatible with Tkinter (`python3-tk`).

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 💻 Development

### Setting up Development Environment

```bash
# Clone and setup
git clone https://github.com/afyonluoglu/Python-program-manager.git
cd Python-program-manager
python -m venv venv

# Activate virtual environment
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt
```

### Code Style

- Follow PEP 8 guidelines
- Use descriptive variable and function names
- Maintain UTF-8 encoding for all Python files
- Keep comprehensive method documentation synchronized with `pm_method_info.md`

---

## 🐛 Troubleshooting

### Common Issues

1. **Tkinter not found**: Install `python3-tk` on Debian/Ubuntu systems (`sudo apt-get install python3-tk`).
2. **High DPI scaling**: The application automatically handles Windows DPI awareness via ctypes.
3. **Execution permissions**: Ensure scripts have proper execution permissions on Unix environments.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author

**Mustafa Afyonluoglu**
- GitHub: [@afyonluoglu](https://github.com/afyonluoglu)

---

## 🙏 Acknowledgments

- Built with Python and Tkinter
- Inspired by the need for better Python project organization and inspection
- Thanks to the open-source Python community for continuous support

# PVC - Prompt Version Control 🚀

**Git for Prompts** — A minimalistic CLI utility for local prompt versioning.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![SQLite](https://img.shields.io/badge/SQLite-3-green.svg)
![License](https://img.shields.io/badge/No%20Pip%20Required-Zero%20Dependency-brightgreen.svg)

PVC is a single-file Python utility that provides version control for text prompts using SQLite. No external dependencies required—just Python 3.8+ and the standard library.

## 📦 Key Features

- **Single File Architecture**: One `pvc.py` file—copy, run, done.
- **Local SQLite Database**: All data stored locally in `prompts.db`.
- **Git-like Workflow**: Familiar commands (`init`, `add`, `log`, `get`, `list`).
- **Zero Dependencies**: Uses only Python standard library (`sqlite3`, `argparse`, `datetime`, `pathlib`, `typing`).
- **Type Hints**: Fully typed codebase for better maintainability.

## 🚀 Quick Start

### Download

Simply download `pvc.py` to your project directory:

```bash
wget https://raw.githubusercontent.com/yourusername/pvc/main/pvc.py
# or
curl -O https://raw.githubusercontent.com/yourusername/pvc/main/pvc.py
```

### Make Executable (Optional)

On Unix-like systems, make the script executable:

```bash
chmod +x pvc.py
```

Now you can run it directly:

```bash
./pvc.py --help
```

Or use Python explicitly:

```bash
python3 pvc.py --help
```

## 📝 Usage Guide

### Initialize Database

Create a new `prompts.db` file in the current directory:

```bash
python3 pvc.py init
```

If the database already exists, you'll see: `Already initialized`

### Add a Prompt

Create a new prompt or add a new version to an existing one:

```bash
# Create a new prompt (first version)
python3 pvc.py add my-prompt "Your prompt text here"

# Add a new version with a commit message
python3 pvc.py add my-prompt "Updated prompt text" -m "v1: Improved clarity"

# Or use --message flag
python3 pvc.py add my-prompt "New version" --message "Added examples"
```

**Behavior:**
- If `slug` doesn't exist → creates new prompt entry and version 1
- If `slug` exists → adds new version (automatically increments version number)

### View Version History

See all versions of a prompt with a formatted log:

```bash
python3 pvc.py log my-prompt
```

Output format:
```
История версий для 'my-prompt':

Ver   Date                 Message                        Preview
----------------------------------------------------------------------------------------------------
2     2024-01-11T12:00:05  v1: Improved clarity           Updated prompt text
1     2024-01-11T11:59:59                                  Your prompt text here
```

### Get Prompt Content

Retrieve the full text of a prompt:

```bash
# Get the latest version
python3 pvc.py get my-prompt

# Get a specific version
python3 pvc.py get my-prompt 1
```

### List All Prompts

Show all prompts in the database with version counts:

```bash
python3 pvc.py list
```

Output:
```
Slug                           Versions
----------------------------------------
my-prompt                      2
another-prompt                 1
```

## 🔄 Complete Workflow Example

Here's a complete example session:

```bash
# 1. Initialize the database
$ python3 pvc.py init
База данных prompts.db создана успешно.

# 2. Create your first prompt
$ python3 pvc.py add greeting "Hello, world! Welcome to PVC."
Промпт 'greeting' сохранен (версия 1).

# 3. Update the prompt with a message
$ python3 pvc.py add greeting "Hello, world! Welcome to PVC - Prompt Version Control." -m "Added full name"
Промпт 'greeting' сохранен (версия 2).

# 4. View the version history
$ python3 pvc.py log greeting

История версий для 'greeting':

Ver   Date                 Message                        Preview
----------------------------------------------------------------------------------------------------
2     2024-01-11T12:05:23  Added full name                Hello, world! Welcome to PVC - Prompt...
1     2024-01-11T12:04:15                                  Hello, world! Welcome to PVC.

# 5. Get the latest version
$ python3 pvc.py get greeting
Hello, world! Welcome to PVC - Prompt Version Control.

# 6. Get an old version
$ python3 pvc.py get greeting 1
Hello, world! Welcome to PVC.

# 7. Create another prompt
$ python3 pvc.py add code-review "Review this code for bugs and suggest improvements."
Промпт 'code-review' сохранен (версия 1).

# 8. List all prompts
$ python3 pvc.py list

Slug                           Versions
----------------------------------------
code-review                    1
greeting                       2
```

## 🗄️ Database Schema

PVC uses a normalized SQLite database structure:

**Table `prompts`:**
- `id` (INTEGER PRIMARY KEY)
- `slug` (TEXT UNIQUE NOT NULL)
- `created_at` (TIMESTAMP NOT NULL)

**Table `versions`:**
- `id` (INTEGER PRIMARY KEY)
- `prompt_id` (INTEGER NOT NULL, FK → prompts.id)
- `version_num` (INTEGER NOT NULL)
- `content` (TEXT NOT NULL)
- `message` (TEXT)
- `created_at` (TIMESTAMP NOT NULL)
- UNIQUE(prompt_id, version_num)

## 📋 Requirements

- **Python**: 3.8 or higher
- **Dependencies**: None (uses only standard library)

## 🛠️ Architecture

PVC is built with two main classes:

- **`Storage`**: Handles all SQLite database operations (CRUD operations, version management)
- **`CLI`**: Processes command-line arguments using `argparse` and executes commands

All database connections use context managers to ensure proper resource cleanup.

## 📄 License

[Specify your license here]

## 🤝 Contributing

Contributions are welcome! Since this is a single-file utility, please maintain:
- Zero external dependencies
- Python 3.8+ compatibility
- Type hints for all functions
- Comprehensive docstrings

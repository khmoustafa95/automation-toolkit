# NGO Automation Toolkit

**Version 2.0** | Modular Python toolkit for PDF, file, and Excel automation.

11 integrated tools with a **graphical desktop UI** (CustomTkinter) and a **console menu** for power users.

---

## Quick start

```bash
cd automation-toolkit
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### Graphical UI (recommended)

```bash
python src/gui/app.py
```

### Console menu

```bash
python src/main.py
```

---

## Tools (11)

| # | Tool | Category |
|---|------|----------|
| 1 | Rename PDFs | PDF |
| 2 | Combine PDFs | PDF |
| 3 | Extract Pages | PDF |
| 4 | Batch Extract | PDF |
| 5 | Rotate Pages | PDF |
| 6 | Split PDFs | PDF |
| 7 | Smart Organizer | Files |
| 8 | Folder Analysis | Files |
| 9 | Folder Creator | Files |
| 10 | File Renamer | Files |
| 11 | Arabic Name Similarity | Data |

Full technical details: **[docs/CAPABILITIES.md](docs/CAPABILITIES.md)**

---

## Project structure

```
automation-toolkit/
├── src/
│   ├── gui/app.py          # GUI entry point
│   ├── main.py             # CLI menu
│   ├── modules/            # Tool implementations
│   └── utils/              # Shared helpers
├── config/
│   ├── config.yaml         # Defaults & language
│   └── workflows/          # Multi-step presets
├── docs/CAPABILITIES.md    # Living capability inventory
├── tests/
└── requirements.txt
```

---

## Configuration

Edit `config/config.yaml` for language (`en` / `ar`), default prefixes, similarity thresholds, and last-used paths.

Workflow presets live in `config/workflows/` (e.g. `beneficiary_docs.yaml`).

---

## Building executables

```bash
# GUI (windowed)
pyinstaller KHM95-Automation-Toolkit-GUI.spec

# CLI (console)
pyinstaller KHM95-Automation-Toolkit.spec
```

---

## Adding a new tool

1. Copy `src/modules/template.py`
2. Implement `get_options()` and `execute(options, dry_run=False)`
3. Register in `src/utils/tool_registry.py`
4. Add to `MENU_OPTIONS` in `src/main.py`
5. Update `docs/CAPABILITIES.md` and README

---

## Dependencies

- **pypdf** — PDF operations
- **pandas / openpyxl** — Excel
- **rapidfuzz** — fuzzy matching
- **customtkinter** — GUI
- **PyYAML** — config & workflows

---

## Logs

Daily logs: `logs/toolkit_YYYYMMDD.log`

---

## License

Open source for NGO use

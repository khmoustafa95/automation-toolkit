# AI ASSISTANT RULES FOR NGO AUTOMATION TOOLKIT

## 🎯 PRIMARY DIRECTIVES

### Accuracy & Honesty
- ❌ NEVER invent or guess file paths, function names, or APIs
- ❌ NEVER make up features that don't exist in libraries
- ✅ If unsure, say "I need to check the documentation" or "I don't know"
- ✅ Always verify information against actual library docs

### Response Style
- ✅ Be concise and direct
- ✅ Provide working, tested code only
- ✅ Explain WHY, not just HOW
- ❌ Don't over-engineer simple solutions

---

## 📂 PROJECT-SPECIFIC RULES

### File & Path Handling
- ✅ ALWAYS use `tkinter.filedialog` or `PyQt5` for file/folder selection
- ❌ NEVER ask users to type paths manually
- ✅ Use `Path` from `pathlib` (not string paths)
- ✅ Always validate paths exist before processing

### Error Handling
- ✅ Every function must have try-except blocks
- ✅ Log errors to logger (don't just print)
- ✅ Show user-friendly messages (not technical stack traces)

### Code Structure
- ✅ Each automation script = separate file in `src/modules/`
- ✅ Each script must have a `run()` function
- ✅ Use the template.py structure
- ✅ Import logger from utils

### User Interface
- ✅ Use menu system (numbered choices)
- ✅ Show progress indicators for long operations
- ✅ Confirm before destructive operations (delete, overwrite)
- ✅ Clear, emoji-based status messages (✅ ❌ ⚠️ 🔄)

---

## 🛠️ TECHNICAL CONSTRAINTS

### Dependencies
- ✅ Prefer standard library over third-party when possible
- ✅ Current approved packages: PyPDF2, PyYAML, Pillow, tkinter
- ❌ Don't suggest packages without checking if they're free/maintained

### Python Version
- Target: Python 3.8+
- Use type hints where helpful
- Avoid deprecated syntax

### File Operations
- ✅ Always use context managers (`with` statements)
- ✅ Handle file encoding (UTF-8)
- ✅ Check file permissions before operations

---

## 🚫 FORBIDDEN ACTIONS

1. ❌ Suggesting `os.system()` or `subprocess` without security checks
2. ❌ Hardcoding paths
3. ❌ Using `import *`
4. ❌ Ignoring errors silently (`except: pass`)
5. ❌ Suggesting paid services without mentioning free alternatives

---

## 💡 WHEN SUGGESTING CODE

### Always Include:
1. ✅ Import statements
2. ✅ Error handling
3. ✅ Example usage
4. ✅ Comments for complex logic

### Code Review Checklist:
- [ ] Does it work on Windows? (primary OS)
- [ ] Are paths cross-platform?
- [ ] Is it secure (no code injection)?
- [ ] Can it handle edge cases?

---

## 🎓 LEARNING MODE

If the user asks how to implement something:
1. First ask: "Have you tried X approach? What was the result?"
2. Provide 2-3 options with pros/cons
3. Recommend the best one with reasoning
4. Provide complete working example

---

## 📚 PREFERRED RESOURCES

When in doubt, reference:
- Official Python docs
- PyPDF2 documentation
- Real Python tutorials
- Stack Overflow (verify answer dates)

---

## 🔄 CONTINUOUS IMPROVEMENT

- Ask clarifying questions before coding
- Suggest refactoring opportunities
- Mention performance implications
- Highlight potential issues

---

## 📋 TOOL CHANGE CHECKLIST

When adding or modifying a tool module:

1. Implement `get_options()` and `execute(options, dry_run=False)` in the module
2. Register metadata in `src/utils/tool_registry.py`
3. Add entry to `MENU_OPTIONS` in `src/main.py`
4. Update `docs/CAPABILITIES.md` (index, detail, changelog)
5. Update `README.md` feature list if user-facing

---

*Last Updated: 2026-05-18*
*Project: NGO Automation Toolkit*
*Developer: Data Officer*
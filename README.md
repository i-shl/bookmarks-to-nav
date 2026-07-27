# bookmarks-to-nav

> Convert browser bookmarks into a beautiful navigation page — dual-mode: a zero-dependency Python script (single static HTML) + a Chrome extension (new tab). Unlimited hierarchy, one-click convert & restore.

English | [中文](README.zh-CN.md)

![Python](https://img.shields.io/badge/Python-3.6+-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)

---

## Do you have a browser bookmarks folder you've been using for years, with hundreds or thousands of websites?

Chrome can save them, but the exported HTML isn't very usable; converting them into a navigation page often breaks the carefully maintained directory structure.

So I built this tool: convert browser bookmarks into a navigation website with one click, preserving unlimited directory hierarchy, and support restoring back to Chrome's HTML bookmark format.

This project doesn't try to be a complex bookmark management platform. Instead, it focuses on solving bookmark data conversion and structure preservation. I provide a minimal working implementation that lets users freely build their own bookmark workflow on top of it.

- For example, some may prefer turning it into a desktop app for one-click conversion instead of a script
- Some may want to build an itab-like navigation page with search box, weather, wallpaper, frequently visited sites, etc.
- Some may want to add AI enhancements, such as AI auto-categorization, tag generation, similar site recommendations, etc.

## Pain Points

> Most tools on the market follow this flow: Chrome bookmarks -> export HTML -> import into tool -> generate navigation, and that's it.

- Most of these tools can only handle top-level directories; multi-level directories get flattened, losing the classification relationships and the original organization
- The conversion is irreversible, making it impossible for long-time users with hundreds or thousands of bookmarks to migrate

> The problem I want to solve is different: how to keep users' bookmark assets accumulated over the years intact, and let them flow freely into whatever form they prefer.

## Core Advantages

- **Integrity**: Preserves unlimited hierarchy and the original bookmark tree structure, keeping the information architecture users have built over years (killer feature)
- **Reversibility**: Two-way conversion between navigation page and Chrome HTML bookmarks (killer feature)
- **Extensibility**: Simple script files, users can freely extend functionality; single HTML file that can be uploaded to any server for instant access
- **Experience**: One-click fast conversion, automatic favicon fetching, mobile adaptation, global search, dark mode

---

## Features

- **One-click convert** — Convert browser-exported bookmarks into a beautiful navigation page
- **Unlimited hierarchy** — Fully supports unlimited nested folders, no matter how deep
- **One-click restore** — Restore the navigation page back to standard bookmark format, importable back to browsers
- **Light/Dark theme** — Theme switching with preference memory
- **Global search** — Real-time search across all bookmarks (name, domain, URL)
- **Tree directory** — Collapsible tree sidebar, fully preserving original directory hierarchy
- **Responsive** — Adapts to PC / tablet / mobile, with full-screen directory on mobile
- **Smart icons** — Auto-extract favicon, fallback to colorful initial avatar on failure
- **Domain display** — Simplified domain shown under each bookmark
- **Recursive stats** — Each folder shows total count of all descendant bookmarks
- **Zero dependencies** — Pure Python standard library, no third-party packages required
- **Auto-detection** — Automatically detects the latest bookmark export file in the current directory

---

## 📸 Preview

### Original bookmark file
![Original bookmarks](html-converter/bookmarks_2026_7_14.png)

### Converted navigation page
![Converted navigation page](html-converter/bookmarks_beautified.png)

### Light mode
Warm paper background + terracotta highlights

### Dark mode
Carbon black + soft orange highlights

---

## Quick Start

### Option 1: Double-click to run (Windows)

1. Export bookmarks from browser (Chrome: Bookmark manager -> `...` -> Export bookmarks)
2. Place the exported `bookmarks_*.html` in the `html-converter/` directory
3. Double-click `html-converter/bookmarks-to-nav.bat`
4. Open the generated `html-converter/bookmarks_beautified.html` to browse

### Option 2: Command line (cross-platform)

Works on **Windows, macOS, Linux**:

```bash
# Enter the html-converter directory first
cd html-converter

# Convert bookmarks (auto-detect latest file)
python3 convert_bookmarks.py

# Specify input file
python3 convert_bookmarks.py my_bookmarks.html

# Restore to standard browser bookmarks
python3 restore_bookmarks.py bookmarks_beautified.html bookmarks_restored.html
```

> Note: macOS/Linux users please ensure Python 3 is installed and use the `python3` command

### Option 3: Chrome extension (new tab override)

1. Open Chrome and navigate to `chrome://extensions/`
2. Enable "Developer mode" (top right toggle)
3. Click "Load unpacked" and select the `extension/` directory
4. Open a new tab — the bookmark navigation page will appear
5. Click the extension icon to import bookmarks (from browser or upload HTML file)

---

## Project Structure

```
bookmarks-to-nav/
├── extension/                        # Chrome extension (new tab override)
│   ├── icons/                        # Extension icons
│   ├── js/                           # newtab logic (parser / storage / search)
│   ├── manifest.json
│   ├── newtab.html / newtab.css
│   └── popup.html / popup.js
├── html-converter/                   # Python script: static HTML conversion
│   ├── bookmarks_2026_7_14.html      # Sample bookmark file
│   ├── bookmarks_2026_7_14.png       # Original bookmark screenshot
│   ├── bookmarks_beautified.html     # Generated navigation page
│   ├── bookmarks_beautified.png      # Navigation page screenshot
│   ├── bookmarks_restored.html       # Restored bookmark file
│   ├── convert_bookmarks.py          # bookmarks -> navigation page
│   ├── restore_bookmarks.py          # navigation page -> bookmarks
│   ├── bookmarks-to-nav.bat          # Windows one-click convert
│   └── nav-to-bookmarks.bat          # Windows one-click restore
├── README.md                         # Project description (English)
└── README.zh-CN.md                   # Project description (Chinese)
```

---

## How It Works

### Conversion flow

```
Browser-exported bookmarks (Netscape HTML)
              |
    Parse <DL><DT> tag tree
    (supports unlimited nesting)
              |
    Build folder/bookmark data structure
              |
    Generate single-file HTML
    (embedded CSS + JS, zero external dependencies)
```

### Restoration flow

```
Beautiful HTML navigation page
              |
    Parse .panel / .card structure
              |
    Rebuild folder hierarchy
              |
    Output standard Netscape bookmark HTML
    (importable to Chrome / Edge / Firefox / Safari)
```

---

## Design Style

| | Light | Dark |
|---|---|---|
| Background | `#faf8f5` warm paper | `#151516` carbon black |
| Sidebar | `#f2eee6` sandy off-white | `#1d1d1f` ink black |
| Highlight | `#c2593f` terracotta | `#e07a5f` soft orange |
| Font | Inter + Fira Mono | Inter + Fira Mono |

---

## Tips

- **Auto-detection** — The script automatically finds the latest `bookmarks_*.html` file, no need to specify manually
- **Multiple exports** — Just run again after each re-export to update the navigation page
- **Offline use** — The generated navigation page is a static single HTML file, fully offline (except initial font loading)
- **Custom colors** — Modify the CSS variables in `convert_bookmarks.py` to customize

---

## Compatibility

| Browser | Supported |
|:---:|:---:|
| Chrome | Yes |
| Edge | Yes |
| Firefox | Yes |
| Safari | Yes |
| Brave | Yes |

| Runtime | Supported |
|:---:|:---:|
| Python 3.6+ | Yes |
| Windows | Yes |
| macOS | Yes |
| Linux | Yes |

---

## License

MIT License — feel free to use, modify, and distribute.

---

> If this project helps you, a Star is appreciated!

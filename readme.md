# PDF Voice Reader (Text-to-Speech)

A lightweight Python desktop application to listen to your French PDF books and documents aloud using Microsoft Edge's neural text-to-speech (`edge-tts`), featuring a French user interface, live paragraph tracking, and automatic reading progress persistence.

---

## Features

* **Smart PDF Extraction**: Automatically merges paragraphs split across pages or line breaks (`PyMuPDF`), supports password-protected PDFs, and filters out headers and footers.
* **Natural Speech Synthesis**: Choose from multiple high-quality French neural voices (`Vivienne`, `Remy`, `Denise`, `Henri`) and adjust playback speed (`-10%` to `+20%`).
* **Seamless Continuous Playback**: Asynchronous prefetch queue downloads upcoming paragraphs in the background for uninterrupted listening.
* **Full Playback Controls**: Play, instant Pause/Resume, Stop, and paragraph-by-paragraph navigation (`Préc.` / `Suiv.`).
* **Automatic Progress Tracking**: Saves the last read page and paragraph index per book in a local JSON file (`reader_progression.json`).

---

## Project Architecture

The codebase follows an **MVC (Model - View - Controller)** pattern to cleanly separate responsibilities:

```text
├── controller.py             # Entry point: coordinates the view, audio engine, and JSON persistence
├── interface.py              # View (Tkinter): pure GUI layer with no business logic
├── audio_engine.py           # Audio Model: asynchronous edge-tts streaming and mpg123 process control
├── pdf_reader.py             # Document Model: paragraph extraction and cleanup via PyMuPDF
├── requirements.txt          # Python dependencies
└── reader_progression.json   # Auto-generated locally to store reading progress
```

---

## Prerequisites & Installation

### 1. Supported Platforms
This application was developed on **Ubuntu** and is compatible with **Linux** and **macOS** systems. 

Because it relies on UNIX process signals (`SIGSTOP` / `SIGCONT`) for instant pause/resume and `mpg123` for audio playback, **native Windows is not supported** (though it can be run on Windows via **WSL2** with audio support enabled).

### 2. System Dependencies
Install **`mpg123`** and **`Tkinter`** using your system's package manager:

* **Ubuntu / Debian**:
  ```bash
  sudo apt update && sudo apt install mpg123 python3-tk
  ```
* **Arch Linux**:
  ```bash
  sudo pacman -S mpg123 tk
  ```
* **macOS (Homebrew)**:
  ```bash
  brew install mpg123 python-tk
  ```

### 3. Python Dependencies
Clone the repository and install the required packages using `requirements.txt`:

```bash
git clone https://github.com
cd your-repository-name

python -m venv venv
source venv/bin/activate

pip install -r requirements.txt
```

---

## Usage

Run the application from the controller:

```bash
python controller.py
```

1. Set the **Page départ** (defaults to `1`, used to skip covers and tables of contents).
2. Click **Ouvrir un PDF** and select your book.
3. Select your preferred **Voix** and **Vitesse**.
4. Click **Lire** to begin listening. Your progress is automatically saved after every paragraph.

---

## License & Terms of Use

This project is **open source** and **strictly non-commercial**.

It is licensed under the **Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)** license:
* **Share**: You are free to copy and redistribute the material in any medium or format.
* **Adapt**: You may remix, transform, and build upon the material.
* **NonCommercial**: You may not use the material, any part of its source code, or modified versions for commercial purposes.

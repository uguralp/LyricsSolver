# 🎵 Lyrics Solver Pro

*Read this in other languages: [Türkçe](README_tr.md)*

Lyrics Solver Pro is a modern, Spotify-themed desktop application that extracts lyrics and speech from audio files (`.mp3`, `.wav`, `.m4a`, etc.) completely offline using **OpenAI's Whisper AI**. It features a beautiful dark UI built with CustomTkinter, drag-and-drop capabilities, and live transcription tracking.

---

## ✨ Features

*   **Completely Offline AI Processing:** No API keys or internet connection required (except for the initial model download).
*   **Spotify-Inspired Modern UI:** A highly responsive, clean dark-mode interface with subtle hover animations and green accents.
*   **Drag & Drop Support:** Simply drag your music files onto the app dropzone.
*   **Live Lyrics & Logs Feedback:** Watch the AI process your audio in real-time with timestamped transcription outputs and terminal logs within the app.
*   **Multiple Model Sizes:** Switch easily between Whisper models (`tiny`, `base`, `small`, `medium`, `large`) balancing speed vs. accuracy.
*   **Language Selection:** Force the AI to use a specific target language or use strict Auto-Detection.
*   **Export as SRT/TXT:** Save the final transcription as a plain text string `(.txt)` or a synced subtitle file `(.srt)`.
*   **Bilingual:** Supports both English and Turkish application languages.

---

## ⚙️ Prerequisites & Setup

To run this application properly on your local machine, you need **Python** and **FFmpeg** installed.

### 1. Install FFmpeg (Required by Whisper)
OpenAI's Whisper uses FFmpeg to process and decode audio. It must be installed on your system.

*   **Windows:** 
    *   Using `winget` (Command Prompt / PowerShell): `winget install "FFmpeg"`
    *   Or using `scoop`: `scoop install ffmpeg`
    *   Or download it manually from the official website and add it to your Windows PATH environment variables.
*   **macOS:** `brew install ffmpeg`
*   **Linux (Ubuntu/Debian):** `sudo apt update && sudo apt install ffmpeg`

### 2. Install Python
Make sure you have **Python 3.8+** installed. You can download it from [python.org](https://www.python.org/downloads/). During installation on Windows, ensure you check the box **"Add Python to PATH"**.

---

## 🚀 Installation

1. **Clone or Download the Repository:**
   ```bash
   git clone https://github.com/yourusername/lyrics_solver.git
   cd lyrics_solver
   ```

2. **Create a Virtual Environment (Optional but Recommended):**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Core Dependencies:**
   Run the following command to install all necessary Python libraries (`customtkinter`, `openai-whisper`, `mutagen`, `tkinterdnd2`, `torch`):
   ```bash
   pip install -r requirements.txt
   ```
   *Note: If you have a dedicated NVIDIA GPU, we recommend downloading the CUDA-enabled version of PyTorch manually from the [official PyTorch website](https://pytorch.org/) to massively speed up transcription times.*

---

## 🎮 Usage

Once dependencies are installed, you can start the UI by running:

```bash
python app.py
```

1. **Select File:** Drag your audio file into the left panel drop zone or click on the zone to bring up a file browser.
2. **Audio Language:** Choose your audio file's language or leave it at "Auto Detect".
3. **AI Model:** Select the whisper model scale. "base" and "small" are great for laptops, "medium" and "large" provide near-perfect transcriptions but require more processing power/time.
4. **Extract:** Click **▶ EXTRACT**, choose where you'd like to save your output `.srt` or `.txt` file, and watch the AI do all the work!

---

## 🛠️ Built With
* [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - A modern and customizable UI library for Python.
* [OpenAI Whisper](https://github.com/openai/whisper) - State-of-the-art robust speech recognition system.
* [TkinterDnD2](https://github.com/pmgagne/tkinterdnd2) - Drag and drop functionality for Tkinter.

## 📝 License
This project is open-sourced under the MIT License.

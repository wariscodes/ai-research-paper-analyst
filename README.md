# AI Research Paper Analyst (Python Edition)

A Python + Streamlit application for analyzing academic research papers using the Gemini API.

## Features
- Upload a PDF and extract selectable text
- Beginner / Undergraduate / Researcher difficulty modes
- Structured analysis: problem statement, methodology, key findings, limitations
- IEEE and APA citation drafts
- Five viva questions with answers and source evidence
- Chat with the uploaded paper using evidence-based Q&A
- Per-browser-session paper storage and chat history

## Requirements
- Python 3.10 or newer
- A Gemini API key from Google AI Studio
- Internet access for Gemini API requests

## Windows setup (PowerShell)

1. Extract the ZIP and open this folder in VS Code.
2. Open the terminal in this folder.
3. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use Command Prompt with:

   ```cmd
   .venv\Scripts\activate.bat
   ```

4. Install Python packages:

   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. Create a file named `.env` in the same folder as `app.py`. Copy the contents of `.env.example` into it and replace the placeholder with your own key:

   ```env
   GEMINI_API_KEY=PASTE_YOUR_KEY_HERE
   GEMINI_MODEL=gemini-3.8-flash
   ```

   Keep `.env` private. Do not upload it to GitHub or share it with anyone.

6. Start the app:

   ```powershell
   streamlit run app.py
   ```

7. Streamlit will show a local URL, normally `http://localhost:8501`. Open it in your browser.

## Notes and limitations
- This version extracts selectable text from PDFs. Scanned/image-only PDFs need OCR and are not supported here.
- At most 45,000 extracted characters are sent to the model to keep prompts manageable.
- Citation output is a draft. Verify bibliographic details against the original publication.
- Each browser session keeps its own paper text and chat state; this is suitable for a local demo, not a complete production multi-user document system.
- Gemini model availability and API key access depend on the Google AI Studio project. If the API returns 401/403, changing Node.js to Python will not by itself fix a Google-side key or permission problem.

# Instagram Joke Meme Reel Generator

A local Python + Streamlit application for creating vertical 9:16 Instagram-style joke/meme reels. Generate a text-over-gradient video, optionally use a background image, choose sample jokes in English, Hindi or Hinglish, and export MP4 plus caption/hashtags.

## Features
- 1080x1920 portrait output (9:16)
- English, Hindi and Hinglish sample jokes
- Custom text and optional background image
- Sparkle motion or sequential text reveal
- MP4 export and caption download
- Optional local Ollama joke generation

## Windows
1. Install Python 3.10 or newer.
2. Extract the ZIP.
3. Double-click `run.bat` (installs dependencies in a local virtual environment).
4. Open the Streamlit URL printed in the terminal.

## Optional Ollama
Install Ollama, start it and download a model, for example:
```bash
ollama pull llama3.2
```
The app can request local joke generation through Ollama's local API. Choose the Ollama mode and model.

## Note
This prototype produces simple text-based reels. It does not post to Instagram, does not include music by default, and does not guarantee viral engagement. Use only images and audio you have permission to use.

## License
MIT

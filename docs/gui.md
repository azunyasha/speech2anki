# GUI

Launch with `speech2anki gui`.

The window lets you choose:

1. Input (file browse or URL paste)
2. Whisper model
3. Device (auto / CPU / CUDA)
4. JLPT filter
5. Output directory

While running it shows:

- Current pipeline stage
- Progress bar
- Estimated remaining time
- Number of cards generated

Generation runs on a background thread so the UI stays responsive.

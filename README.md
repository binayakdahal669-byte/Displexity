# APT - AI Programming Terminal

A keyboard-driven terminal chat agent using OpenRouter API with persistent memory and chat history.

## Features

- 🎨 Modern terminal UI with Textual
- 💬 Chat with AI models via OpenRouter
- 📋 Smart code block detection with copy functionality (Tab + C)
- 💾 Persistent chat history with memory
- ⌨️ Full keyboard navigation (no mouse needed)
- 🔄 Load previous conversations
- 📝 Multi-line input support

## Keyboard Shortcuts

- **Enter** - Send message
- **Shift+Enter** - New line without sending
- **Tab** - Navigate to code blocks
- **C** (on code block) - Copy code to clipboard
- **Ctrl+F** - Focus input field
- **Ctrl+H** - View chat history
- **Ctrl+L** - Clear chat and start new
- **Ctrl+C** - Quit application

## Installation

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Run APT:
```bash
python chat_agent.py
```

## Building Executable

1. Install PyInstaller:
```bash
pip install pyinstaller
```

2. Run the build script:
```bash
python build_exe.py
```

3. Find your executable in the `dist` folder:
   - Windows: `dist/apt.exe`
   - Linux/Mac: `dist/apt`

## Features in Detail

### Code Block Copying
When the AI responds with code blocks (using markdown ```), they become focusable elements:
1. Press Tab to navigate to a code block
2. Press 'c' to copy the code to clipboard
3. Only the code is copied, not the language label

### Chat History
- All conversations are automatically saved to `apt_history.json`
- Press Ctrl+H to view and load previous chats
- Use arrow keys to navigate, Enter to load
- Last 50 chats are kept

### Memory
- The app remembers your last conversation on startup
- Each chat maintains full context
- Switch between different conversations via history

### Multi-line Input
- Press Shift+Enter to add new lines
- Press Enter alone to send the message

## Configuration

The API key is in `chat_agent.py`. You can modify it or use environment variables:

```python
self.api_key = os.getenv("OPENROUTER_API_KEY", "your-key-here")
```

## Models

Default model is `openai/gpt-3.5-turbo`. Change it in the code to any OpenRouter supported model.

## Troubleshooting

If clipboard copy doesn't work:
- Windows: Should work out of the box
- Linux: Install `xclip` or `xsel`
- Mac: Should work out of the box

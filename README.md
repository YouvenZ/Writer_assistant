<div align="center">

# 🖋️ LiteLLM TeXstudio Assistant

### AI-Powered Writing Companion for LaTeX

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![LiteLLM](https://img.shields.io/badge/LiteLLM-Powered-00D4AA?style=for-the-badge&logo=openai&logoColor=white)](https://github.com/BerriAI/litellm)
[![TeXstudio](https://img.shields.io/badge/TeXstudio-4.x+-008080?style=for-the-badge&logo=latex&logoColor=white)](https://www.texstudio.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

<br/>

<img src="https://raw.githubusercontent.com/YouvenZ/Writer_assistant/main/assets/logo.png" alt="LiteLLM TeXstudio Assistant Logo" width="200"/>

<br/>

**Transform your LaTeX writing experience with the power of AI**

[📺 Watch Demo](#-demo) • [🚀 Quick Start](#-quick-start) • [📖 Documentation](#-usage) • [🤝 Contributing](#-contributing)

---

</div>

## 📺 Demo

<div align="center">

<!-- Replace VIDEO_ID with your actual YouTube video ID -->
[![Watch the Demo](https://img.youtube.com/vi/VIDEO_ID/maxresdefault.jpg)](https://www.youtube.com/watch?v=o1GaiDhBfts)

*Click to watch the full tutorial on YouTube*

</div>

---

## ✨ Features

<table>
<tr>
<td width="50%">

### 📝 Text Enhancement
Improve, expand, proofread, and summarize your LaTeX content with intelligent suggestions

### 🔢 Math Assistant
Convert natural language to LaTeX equations, solve, simplify, and verify mathematical expressions

### ✍️ Free-Form Writing
Generate LaTeX content from scratch using custom instructions and templates

</td>
<td width="50%">

### 🌍 Multi-Language Support
Translate text while preserving all LaTeX formatting and commands

### 🤖 Multiple AI Providers
OpenAI, Anthropic, Google, Cohere, Ollama, and LlamaFile support

### ⚡ Smart Features
Real-time streaming, 24h caching, auto-retry with fallback models

</td>
</tr>
</table>

---

## 📁 Project Structure

```
Writter_assistant/
├── 📄 litellm_script.py          # Main Python backend
├── 📄 llm_engine.py              # LLM utilities and helpers
├── 📜 macroTexStudio - prompt    # Text enhancement macro
├── 📜 macroTexStudio - math      # Math assistant macro
├── 📜 macroTexStudio - free-text # Free-form generation macro
├── 🔐 .env                       # API keys (create from template)
└── 📋 example.env                # Configuration template
```

---

## 🚀 Quick Start

### Prerequisites

| Requirement | Version |
|-------------|---------|
| Python | 3.8+ |
| TeXstudio | 4.x+ |

### Step 1: Install Dependencies

```bash
pip install litellm python-dotenv requests pydantic
```

### Step 2: Configure API Keys

```bash
# Copy the template
cp example.env .env
```

Edit `.env` with your credentials:

```env
# Choose your default model
LLM_MODEL=gpt-4

# API Keys (set only what you need)
OPENAI_API_KEY=sk-your-key-here
ANTHROPIC_API_KEY=your-key-here
GOOGLE_API_KEY=your-key-here

# For local models (optional)
OLLAMA_BASE_URL=http://localhost:11434
```

### Step 3: Install Macros in TeXstudio

1. Open TeXstudio → **Macros** → **Edit Macros**
2. Create three new macros:

| Macro File | Suggested Name | Shortcut |
|------------|----------------|----------|
| `macroTexStudio - prompt` | AI Text Assistant | `Ctrl+Alt+T` |
| `macroTexStudio - math` | AI Math Assistant | `Ctrl+Alt+M` |
| `macroTexStudio - free-text` | AI Free Form | `Ctrl+Alt+F` |

3. Update paths in each macro:

```javascript
var python_path = "C:\\path\\to\\python.exe";
var script_path = "C:\\path\\to\\litellm_script.py";
```

---

## 📖 Usage

<details>
<summary><b>📝 Text Enhancement Macro</b></summary>

1. **Select text** in your LaTeX document
2. Run the **AI Text Assistant** macro (`Ctrl+Alt+T`)
3. Choose an action:
   - ✅ Improve it
   - ✅ Expand it
   - ✅ Proofread it
   - ✅ Summarize it
   - ✅ Translate it
   - ✅ Make it formal
   - ✅ And more...

</details>

<details>
<summary><b>🔢 Math Assistant Macro</b></summary>

1. **Select a math expression** or natural language description
2. Run the **AI Math Assistant** macro (`Ctrl+Alt+M`)
3. Choose an operation:
   - 📐 Convert natural language to LaTeX
   - 📐 Explain this equation
   - 📐 Simplify this equation
   - 📐 Solve this equation
   - 📐 Verify this solution

</details>

<details>
<summary><b>✍️ Free-Form Generation</b></summary>

1. Optionally **select context text**
2. Run the **AI Free Form** macro (`Ctrl+Alt+F`)
3. Enter your instructions or use a template
4. AI generates LaTeX content at your cursor

</details>

---

## ⚙️ Configuration Options

| Option | Description | Values |
|--------|-------------|--------|
| **Provider** | AI service provider | Cloud, Ollama, LlamaFile |
| **Model** | Specific AI model | GPT-4, Claude, Gemini, etc. |
| **Temperature** | Response creativity | 0.1 (Conservative) → 1.0 (Creative) |
| **Max Tokens** | Response length limit | 500 → 4000+ |
| **Streaming** | Real-time output | Yes / No |
| **Retry** | Auto-retry on failure | Yes / No |
| **Cache** | Use cached responses | Yes / No (24h validity) |
| **Keep Original** | Preserve input text | Yes / No |

---

## 🔧 Supported Models

<table>
<tr>
<th>☁️ Cloud Providers</th>
<th>🖥️ Local Models</th>
</tr>
<tr>
<td>

| Provider | Models |
|----------|--------|
| **OpenAI** | gpt-3.5-turbo, gpt-4, gpt-4-turbo |
| **Anthropic** | claude-3-sonnet, claude-3-haiku, claude-3-opus |
| **Google** | gemini-pro, gemini-1.5-pro |
| **Cohere** | command-nightly, command-light-nightly |

</td>
<td>

| Provider | Example |
|----------|---------|
| **Ollama** | `ollama/llama3` |
| **Ollama** | `ollama/gemma2:2b` |
| **Ollama** | `ollama/codellama` |
| **LlamaFile** | `llamafile/model-name` |

</td>
</tr>
</table>

---

## 🛠️ CLI Usage

```bash
# Improve text
python litellm_script.py "Your text here" --action improve --model gpt-4

# Translate to Spanish
python litellm_script.py "Hello world" --action translate --language spanish

# Use local Ollama model
python litellm_script.py "Expand this" --action expand --model ollama/llama3

# Utility commands
python litellm_script.py --list-local      # List available local models
python litellm_script.py --show-usage      # View token usage statistics
python litellm_script.py --clear-cache     # Clear cached responses
```

---

## 📊 Token Usage Tracking

```bash
python litellm_script.py --show-usage
```

```
╔══════════════════════════════════════╗
║     Token Usage Statistics           ║
╠══════════════════════════════════════╣
║ Total tokens used: 15,234            ║
║                                      ║
║ By model:                            ║
║   • gpt-4: 10,000 tokens             ║
║   • gpt-3.5-turbo: 5,234 tokens      ║
║                                      ║
║ By action:                           ║
║   • improve: 8,000 tokens            ║
║   • expand: 7,234 tokens             ║
╚══════════════════════════════════════╝
```

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| ❌ "No text provided" | Select text before running the macro |
| ❌ "Authentication error" | Check your API key in `.env` |
| ❌ "Connection error" | Verify internet connection or local model server |
| ❌ "Model not found" | Use `--list-local` to see available models |

---

## 🔒 Security

> ⚠️ **Important**: Never commit your `.env` file with real API keys!

- ✅ `.gitignore` is configured to exclude `.env` files
- ✅ Use environment variables for CI/CD
- ✅ Consider using secret management tools for production

---

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. 🍴 Fork the repository
2. 🌿 Create a feature branch (`git checkout -b feature/amazing-feature`)
3. 💾 Commit your changes (`git commit -m 'Add amazing feature'`)
4. 📤 Push to the branch (`git push origin feature/amazing-feature`)
5. 🔃 Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** - see the [LICENSE](LICENSE) file for details.

---

<div align="center">

### ⭐ Star this repo if you find it helpful!

**Made with ❤️ for LaTeX writers who want AI superpowers**

<br/>

[![GitHub stars](https://img.shields.io/github/stars/YouvenZ/Writer_assistant?style=social)](https://github.com/YouvenZ/Writer_assistant)
[![GitHub forks](https://img.shields.io/github/forks/YouvenZ/Writer_assistant?style=social)](https://github.com/YouvenZ/Writer_assistant/fork)
[![GitHub watchers](https://img.shields.io/github/watchers/YouvenZ/Writer_assistant?style=social)](https://github.com/YouvenZ/Writer_assistant)

</div>

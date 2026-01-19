# AI Calendar

<img src="./assets/Alfred_workflow_screenshot.png" alt="Alfred_workflow_screenshot" style="zoom:20%;" />

An intelligent Alfred workflow that creates calendar events and reminders using natural language input. Powered by OpenAI API with bilingual support (English & Chinese).

![macOS](https://img.shields.io/badge/macOS-10.15+-blue)
![Alfred](https://img.shields.io/badge/Alfred-4.0+-purple)
![License](https://img.shields.io/badge/license-MIT-green)

---

## Features

- **Natural Language Input** - Create events by typing naturally, e.g., `event tomorrow 3pm meeting`
- **Bilingual Support** - Works with both English and Chinese input
- **Smart Date Parsing** - Understands "tomorrow", "next Monday", "weekend", etc.
- **Automatic Calendar Selection** - Intelligently picks the best calendar/list
- **Recurring Events** - Support for daily, weekly, monthly, and weekday recurrence
- **Location Support** - Add locations to your calendar events

---

## Installation

### Prerequisites

| Requirement | Version | Notes |
|-------------|---------|-------|
| macOS | 10.15+ | Required for AppleScript/JXA |
| Alfred | 4.0+ | Powerpack license required |
| Python | 3.x | Pre-installed on macOS |
| OpenAI API Key | - | Get from [platform.openai.com](https://platform.openai.com/api-keys) |

### Steps

1. **Download** the latest `AI.Calendar.alfredworkflow` from [Releases](../../releases)

2. **Double-click** the file to import into Alfred

3. **Configure API Key**:
   - Open Alfred Preferences → Workflows → AI Calendar
   - Click the `[x]` icon (top right)
   - Add variable: `OPENAI_API_KEY` = `your-api-key`

4. **Grant Permissions** (on first use):
   - System Settings → Privacy & Security → Calendar → Enable Alfred
   - System Settings → Privacy & Security → Reminders → Enable Alfred

---

## Usage

### Calendar Events

```bash
# Basic event
event tomorrow 3pm meeting

# With location
event friday 7pm dinner at Olive Garden

# All-day event
event next monday vacation

# Recurring event
event every friday 5pm weekly review

# Chinese input
event 明天下午3点开会
event 每周五下午5点会议
```

### Reminders

```bash
# Basic reminder
remind buy groceries tomorrow

# With specific time
remind call mom tomorrow 6pm

# Chinese input
remind 明天买菜
remind 下周一交报告
```

### Time Keywords

| Keyword | Time |
|---------|------|
| morning | 09:00 |
| noon | 12:00 |
| afternoon | 14:00 |
| evening | 18:00 |
| night | 19:00 |

### Date Keywords

| Keyword | Description |
|---------|-------------|
| today | Current day |
| tomorrow | Next day |
| day after tomorrow | In 2 days |
| weekend | This/next Saturday |
| next Monday/Tuesday/... | Next occurrence |

### Recurrence (Calendar only)

| Keyword | Pattern |
|---------|---------|
| every day / daily | Daily |
| every week / weekly | Weekly |
| every month / monthly | Monthly |
| weekdays | Monday to Friday |

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      User Input                              │
│                Alfred Keyword Trigger                        │
│            event <input>  │  remind <input>                      │
└─────────────────┬───────────────┬───────────────────────────┘
                  │               │
                  ▼               ▼
┌─────────────────────┐ ┌─────────────────────┐
│ keyword_event_v1.py │ │ keyword_remind_v1.py│
│  Calendar Events    │ │     Reminders       │
└─────────┬───────────┘ └──────────┬──────────┘
          │                        │
          └───────────┬────────────┘
                      ▼
┌─────────────────────────────────────────────────────────────┐
│                    AI Parsing Layer                          │
│  ┌────────────────────────────────────────────────────────┐ │
│  │                  parse_with_ai()                        │ │
│  │  • Pre-calculated dates (avoids AI calculation errors) │ │
│  │  • Time mapping (morning→09:00, afternoon→14:00)       │ │
│  │  • Recurrence detection                                 │ │
│  └────────────────────────────────────────────────────────┘ │
│                           │                                  │
│                           ▼                                  │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              OpenAI API (gpt-4o-mini)                   │ │
│  │              temperature: 0.1 | max_tokens: 500         │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────┬───────────────────────────────┘
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   macOS Integration                          │
│  ┌──────────────────────┐  ┌──────────────────────────────┐ │
│  │  Calendar.app (JXA)  │  │   Reminders.app (AppleScript)│ │
│  │  • Auto calendar     │  │   • Smart list matching      │ │
│  │  • RRULE recurrence  │  │   • Category mapping         │ │
│  └──────────────────────┘  └──────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

---

## File Structure

```
ai-calendar/
├── keyword_event_v1.py      # Calendar event script
├── keyword_remind_v1.py     # Reminder script
├── icon.png                 # Workflow icon
├── info.plist               # Alfred configuration
├── LICENSE                  # MIT License
└── README.md                # This file
```

---

## Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | Yes | Your OpenAI API key |

### Calendar Selection Priority

The workflow automatically selects the best calendar:

1. Work
2. Personal
3. Calendar
4. First available (excluding system calendars)

### Reminder List Mapping

| Category | Matched Lists |
|----------|---------------|
| Work | Work, FIU, Office, Tasks |
| Family | Family, Home, Shared |
| Personal | Personal, Tasks, Reminders (default) |

---

## Troubleshooting

### "API Key not configured"

1. Open Alfred Preferences → Workflows → AI Calendar
2. Click `[x]` icon (top right)
3. Ensure `OPENAI_API_KEY` is set correctly

### "No calendars found" / "No reminder lists found"

1. System Settings → Privacy & Security → Calendar/Reminders
2. Enable Alfred
3. Restart Alfred if needed

### API Timeout

1. Check internet connection
2. Verify API key is valid and has credits
3. Try again later

### Date Parsing Issues

- Use explicit dates: "January 20th 3pm" instead of "day after tomorrow"
- Try English input if Chinese fails

---

## Development

### Tech Stack

- **Language**: Python 3.x (macOS built-in)
- **AI Model**: OpenAI gpt-4o-mini
- **macOS Integration**: AppleScript / JXA
- **Platform**: Alfred Workflow

### Key Design Decisions

1. **Pre-calculated Dates**: All date calculations are done in Python before sending to AI, avoiding LLM calculation errors

2. **Low Temperature (0.1)**: Ensures consistent, predictable output from the AI model

3. **Bilingual Prompts**: System prompt includes examples in both English and Chinese

4. **No External Dependencies**: Uses only Python standard library for maximum portability

---

## Future Roadmap

- [ ] Extract shared functions to common module
- [ ] Support editing/deleting events
- [ ] Query existing events
- [ ] Recurring reminders support
- [ ] Local LLM support (Ollama)
- [ ] Caching layer to reduce API calls

---

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## Acknowledgments

- [Alfred](https://www.alfredapp.com/) - Productivity app for macOS
- [OpenAI](https://openai.com/) - GPT API for natural language processing

---

*Made with ❤️ for productivity enthusiasts*

# AI Calendar - Technical Documentation

## 📋 Project Overview

An intelligent calendar/reminder assistant based on Alfred + OpenAI API, supporting natural language input in both English and Chinese, automatically creating macOS Calendar events and Reminders.

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INPUT                               │
│                    Alfred Keyword Trigger                        │
│              event <input>  │  remind <input>                        │
└──────────────────┬────────────────┬─────────────────────────────┘
                   │                │
                   ▼                ▼
┌──────────────────────┐  ┌──────────────────────┐
│  keyword_event_v1.py │  │ keyword_remind_v1.py │
│    Calendar Events   │  │     Reminders        │
└──────────┬───────────┘  └──────────┬───────────┘
           │                         │
           └────────────┬────────────┘
                        ▼
┌─────────────────────────────────────────────────────────────────┐
│                    SHARED COMPONENTS                             │
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │  check_api_key  │  │ get_next_weekday│  │get_weekend_date │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
└──────────────────────────────┬──────────────────────────────────┘
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                      AI PARSING LAYER                            │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                    parse_with_ai()                         │  │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────────────┐  │  │
│  │  │Date Builder │ │Time Parser  │ │ Recurrence Handler  │  │  │
│  │  │ • tomorrow  │ │ • morning   │ │ • daily/weekly      │  │  │
│  │  │ • Mon-Sun   │ │   09:00     │ │ • monthly/weekdays  │  │  │
│  │  │ • weekend   │ │ • afternoon │ │ • end date support  │  │  │
│  │  │             │ │   14:00     │ │                     │  │  │
│  │  │             │ │ • night     │ │                     │  │  │
│  │  │             │ │   19:00     │ │                     │  │  │
│  │  └─────────────┘ └─────────────┘ └─────────────────────┘  │  │
│  └───────────────────────────────────────────────────────────┘  │
│                               │                                  │
│                               ▼                                  │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │              OpenAI API (gpt-4o-mini)                      │  │
│  │              temperature: 0.1 | max_tokens: 500            │  │
│  └───────────────────────────────────────────────────────────┘  │
└──────────────────────────────┬──────────────────────────────────┘
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                    macOS INTEGRATION                             │
│  ┌─────────────────────────┐  ┌─────────────────────────────┐  │
│  │   Calendar.app (JXA)    │  │   Reminders.app (AS)        │  │
│  │  • get_available_cals   │  │  • get_available_lists      │  │
│  │  • find_best_calendar   │  │  • find_best_reminder_list  │  │
│  │  • create_calendar_evt  │  │  • create_reminder          │  │
│  │  • RRULE recurrence     │  │  • category mapping         │  │
│  └─────────────────────────┘  └─────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 File Structure

```
AI Calendar Workflow/
├── keyword_event_v1.py      # Calendar event script
├── keyword_remind_v1.py     # Reminder script
├── icon.png                 # Workflow icon
└── info.plist               # Alfred configuration file
```

---

## 🔧 Module Details

### 1. Configuration

| Item | Type | Description |
|------|------|-------------|
| `OPENAI_API_KEY` | Environment Variable | OpenAI API key, configured in Alfred Workflow settings |

### 2. Helper Functions

| Function | Purpose | Shared |
|----------|---------|--------|
| `check_api_key()` | Verify API key is configured | ✅ |
| `get_next_weekday(day)` | Get next occurrence of a weekday | ✅ |
| `get_this_or_next_weekday(day)` | Get this or next week's weekday | ✅ |
| `get_weekend_date()` | Intelligently get weekend date | ✅ |

### 3. AI Parsing

**parse_with_ai(user_input)** - Core parsing function

```python
# Input examples
"tomorrow 3pm meeting"
"every friday 5pm meeting"
"weekend grocery shopping"

# Output JSON
{
  "title": "Meeting",
  "date": "2025-01-20",
  "time": "15:00",
  "duration": 60,           # event only
  "recurrence": "weekly",   # event only
  "recurrence_end": null,   # event only
  "list": "Work",           # reminder only
  "location": "",
  "notes": ""
}
```

**Prompt Design Key Points:**
- Pre-calculate all dates to avoid AI calculation errors
- Clear time mapping table
- Bilingual examples (English and Chinese)
- temperature=0.1 ensures consistent output

### 4. macOS Integration

#### Calendar.app

| Function | Technology | Description |
|----------|------------|-------------|
| `get_available_calendars()` | JXA | Get all calendar lists |
| `find_best_calendar()` | Python | Priority-based calendar matching |
| `create_calendar_event()` | AppleScript | Create event (supports RRULE) |

**Calendar Priority:** Work > Personal > Calendar > Others (excluding system calendars)

#### Reminders.app

| Function | Technology | Description |
|----------|------------|-------------|
| `get_available_reminder_lists()` | AppleScript | Get all reminder lists |
| `find_best_reminder_list()` | Python | Category mapping match |
| `create_reminder()` | AppleScript | Create reminder |

**List Category Mapping:**
- Work: FIU, Office, Tasks → Work-related
- Family: Home, Shared → Family-related
- Personal: Default → Personal items

---

## 🔄 Data Flow

```
User Input
    │
    ▼
┌─────────────────────┐
│  Natural Language   │  "tomorrow 3pm meeting at Starbucks"
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Date/Time Calc    │  Pre-calculate: tomorrow = 2025-01-20
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   OpenAI API Call   │  gpt-4o-mini + System Prompt
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   JSON Response     │  {title, date, time, location...}
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Calendar/List      │  Auto-select best calendar/list
│  Auto-Selection     │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  AppleScript/JXA    │  Create event/reminder
│  Execution          │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  User Feedback      │  ✅ Success message + details
└─────────────────────┘
```

---

## 📊 Feature Comparison

| Feature | keyword_event_v1.py | keyword_remind_v1.py |
|---------|---------------------|----------------------|
| Target App | Calendar.app | Reminders.app |
| Time Specification | Start time + duration | Due time |
| All-day Events | ✅ Supported | ❌ N/A |
| Recurring Events | ✅ RRULE format | ❌ Not supported |
| Location Info | ✅ Supported | ❌ Not supported |
| Category/List | Auto-select calendar | Smart category matching |
| Script Technology | JXA + AppleScript | AppleScript |

---

## 🚀 Deployment Guide

### 1. Requirements
- macOS 10.15+
- Python 3.x (pre-installed)
- Alfred 4+ (Powerpack)
- OpenAI API Key

### 2. Installation Steps
1. Import Alfred Workflow
2. Set environment variable `OPENAI_API_KEY`
3. Grant Calendar and Reminders access permissions

### 3. Usage
```bash
# Create calendar events
event tomorrow 3pm meeting
event every friday 5pm meeting
event weekend team building

# Create reminders
remind buy groceries tomorrow
remind workout this weekend
remind submit report next monday
```

---

## 🔮 Future Upgrade Directions

### Short-term Optimizations
- [ ] Extract shared functions to common module
- [ ] Add configuration file support
- [ ] Enhanced error handling

### Feature Extensions
- [ ] Support editing/deleting events
- [ ] Support querying schedule
- [ ] Multi-language output options
- [ ] Reminders recurrence support

### Architecture Improvements
- [ ] Local LLM support (Ollama)
- [ ] Caching layer to reduce API calls
- [ ] Logging system

---

## 📝 Version History

| Version | Date | Changes |
|---------|------|---------|
| v1.0 | 2025-01 | Initial release, full functionality |

---

*Last updated: 2025-01-18*

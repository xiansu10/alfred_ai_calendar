# AI Calendar - Deployment Guide

> This guide is for redeploying AI Calendar Alfred Workflow after changing devices or reinstalling the system.

---

## 📋 Prerequisites

| Item | Requirement | Notes |
|------|-------------|-------|
| macOS | 10.15+ | Required for AppleScript/JXA support |
| Alfred | 4.0+ | Powerpack license required |
| Python | 3.x | Pre-installed on macOS |
| OpenAI API Key | Valid key | Get from [platform.openai.com](https://platform.openai.com/api-keys) |

---

## 🚀 Deployment Steps

### Step 1: Install Alfred

If Alfred is not installed on the new device:

1. Visit [alfredapp.com](https://www.alfredapp.com/) to download Alfred
2. Install and launch Alfred
3. Activate **Powerpack** license (required for Workflow functionality)

---

### Step 2: Import Workflow

**Method A: Import from backup file**

1. Locate your backed up `AI Calendar.alfredworkflow` file
2. **Double-click** the file, Alfred will automatically show import confirmation
3. Click **Import** to complete

**Method B: Sync from iCloud/Cloud Drive**

If you use Alfred's cloud sync feature:

1. Open **Alfred Preferences** → **Advanced**
2. Click **Set sync folder...**
3. Select the previously synced folder (e.g., iCloud Drive)
4. Workflow will sync automatically

---

### Step 3: Configure API Key

This is the most critical step, **required for every redeployment**:

1. Open **Alfred Preferences** (shortcut `⌘ + ,`)
2. Click the **Workflows** tab
3. Select **AI Calendar** from the left sidebar
4. Click the **[x]** icon in the top right (Environment Variables)
5. Add variable:

| Name | Value |
|------|-------|
| `OPENAI_API_KEY` | `sk-xxxxxxxxxxxxxxxx` (your API Key) |

6. Click **Save**

> ⚠️ **Security Note**: API Key is stored only in local Alfred configuration, never uploaded or shared

---

### Step 4: Grant System Permissions

On first use, macOS will request the following permissions:

#### Calendar Permission
1. Run `event test event` to trigger permission request
2. System shows **"Alfred wants to access your Calendar"**
3. Click **OK** to allow

#### Reminders Permission
1. Run `remind test reminder` to trigger permission request
2. System shows **"Alfred wants to access your Reminders"**
3. Click **OK** to allow

#### Manual Permission Check (if popup doesn't appear)

1. Open **System Settings** → **Privacy & Security**
2. Click **Calendar** → Ensure **Alfred** is checked
3. Click **Reminders** → Ensure **Alfred** is checked
4. Click **Automation** → Expand **Alfred** → Ensure **Calendar** and **Reminders** are checked

---

### Step 5: Verify Installation

Run these test commands to confirm everything works:

```bash
# Test calendar event creation
event tomorrow 3pm test event

# Test reminder creation
remind test reminder tomorrow
```

**Expected Results:**
- ✅ Success message displayed
- ✅ Event/reminder appears in the corresponding app

---

## 🔧 Troubleshooting

### Issue 1: "API Key not configured"

**Cause**: Environment variable not set

**Solution**:
1. Alfred Preferences → Workflows → AI Calendar
2. Click [x] icon in top right
3. Confirm `OPENAI_API_KEY` is correctly filled

---

### Issue 2: "No calendars found" / "No reminder lists found"

**Cause**: System permissions not granted

**Solution**:
1. System Settings → Privacy & Security → Calendar/Reminders
2. Check Alfred
3. May need to restart Alfred

---

### Issue 3: API Call Timeout

**Cause**: Network issues or unstable API service

**Solution**:
1. Check network connection
2. Confirm API key is valid and has credits
3. Try again later

---

### Issue 4: Date Parsing Errors

**Cause**: AI model returned abnormal response

**Solution**:
1. Try more explicit expressions, e.g., "January 20th 3pm" instead of "day after tomorrow afternoon"
2. Test with English input: "tomorrow 3pm meeting"

---

## 📦 Backup Recommendations

For easier future migration, back up the following:

| Backup Item | Location/Method | Notes |
|-------------|-----------------|-------|
| Workflow file | Right-click Export → Save `.alfredworkflow` | Contains all scripts and configuration |
| API Key | Secure password manager | **Do not** store in plain text files |
| Alfred Sync | Alfred Preferences → Advanced → Set sync folder | Optional, auto-syncs all Workflows |

---

## 📝 Quick Reference Card

```
┌─────────────────────────────────────────────────────┐
│            AI Calendar Quick Reference               │
├─────────────────────────────────────────────────────┤
│                                                     │
│  📅 Create Calendar Events                          │
│  ─────────────────────────                          │
│  event tomorrow 3pm meeting                           │
│  event friday 7pm dinner at Olive Garden              │
│  event every monday 9am standup                       │
│  event january 25 all day vacation                    │
│                                                     │
│  🔔 Create Reminders                                │
│  ─────────────────────────                          │
│  remind buy groceries tomorrow                         │
│  remind submit report next monday                      │
│  remind workout this weekend                           │
│                                                     │
│  ⏰ Time Keywords                                   │
│  ─────────────────────────                          │
│  morning = 09:00  afternoon = 14:00  night = 19:00 │
│  tomorrow / day after tomorrow / weekend / next X   │
│                                                     │
│  🔁 Recurring Events (Calendar only)               │
│  ─────────────────────────                          │
│  daily / weekly / monthly / weekdays                │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## 🆘 Getting Help

If you encounter issues not covered in this guide:

1. Check Alfred's Debug mode (Workflows → 🐞 icon in bottom right)
2. Check OpenAI API status: [status.openai.com](https://status.openai.com)
3. Check API Key balance: [platform.openai.com/usage](https://platform.openai.com/usage)

---

*Document Version: v1.0 | Last Updated: 2025-01-18*

#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import json
import os
import urllib.request
import subprocess
from datetime import datetime, timedelta

# ==================== Configuration ====================
API_KEY = os.getenv('OPENAI_API_KEY')

# ==================== Helper Functions ====================
def check_api_key():
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("⚠️ API Key not configured\n\n")
        print("Please set OPENAI_API_KEY in Alfred Workflow settings:\n")
        print("1. Open Alfred Preferences → Workflows")
        print("2. Select AI Calendar")
        print("3. Click [x] icon (top right)")
        print("4. Add: OPENAI_API_KEY = your_key")
        return False
    return True

def get_next_weekday(target_day):
    """Calculate next occurrence of a weekday (0=Monday, 6=Sunday)"""
    today = datetime.now()
    days_ahead = target_day - today.weekday()
    if days_ahead <= 0:
        days_ahead += 7
    return today + timedelta(days=days_ahead)

def get_this_or_next_weekday(target_day):
    """Get this week's weekday if future, otherwise next week"""
    today = datetime.now()
    days_ahead = target_day - today.weekday()
    if days_ahead > 0:
        return today + timedelta(days=days_ahead)
    else:
        return today + timedelta(days=days_ahead + 7)

def get_weekend_date():
    """Get the appropriate weekend date (Saturday)"""
    today = datetime.now()
    current_weekday = today.weekday()
    
    if current_weekday == 5:  # Today is Saturday
        return today
    elif current_weekday == 6:  # Today is Sunday
        return get_next_weekday(5)  # Next Saturday
    else:  # Monday to Friday
        return get_this_or_next_weekday(5)  # This Saturday

def get_available_reminder_lists():
    """Get list of all available reminder lists"""
    applescript = '''
tell application "Reminders"
    set listNames to name of every list
    return listNames
end tell
'''
    try:
        result = subprocess.run(
            ['osascript', '-e', applescript],
            check=True,
            capture_output=True,
            text=True
        )
        lists = result.stdout.strip().split(', ')
        return [l.strip() for l in lists if l.strip()]
    except:
        return []

def find_best_reminder_list(target_category, available_lists):
    """Find the best reminder list based on category"""
    
    category_mapping = {
        'Work': ['Work', 'work', 'FIU', 'Office', 'Tasks', 'To Do'],
        'Family': ['Family', 'family', 'Home', 'Shared', 'Together'],
        'Personal': ['Personal', 'personal', 'Tasks', 'To Do', 'Reminders']
    }
    
    preferred_names = category_mapping.get(target_category, [])
    
    # Try exact match
    for preferred in preferred_names:
        for available in available_lists:
            if available.lower() == preferred.lower():
                return available
    
    # Try partial match
    for preferred in preferred_names:
        for available in available_lists:
            if preferred.lower() in available.lower():
                return available
    
    # Last resort
    return available_lists[0] if available_lists else 'Reminders'

# ==================== AI Parsing ====================
def parse_with_ai(user_input):
    """Parse user input with OpenAI API"""
    
    today = datetime.now()
    tomorrow = today + timedelta(days=1)
    weekday = today.strftime('%A')
    
    next_monday = get_next_weekday(0)
    next_wednesday = get_this_or_next_weekday(2)
    next_friday = get_next_weekday(4)
    next_saturday = get_next_weekday(5)
    next_sunday = get_next_weekday(6)
    weekend = get_weekend_date()
    
    system_prompt = f"""You are a reminder parsing assistant. Convert user's natural language (Chinese or English) into structured JSON.

Current info:
- Today: {today.strftime('%Y-%m-%d')} ({weekday})
- Time: {today.strftime('%H:%M')}

Time expressions - USE EXACT DATES:
- "明天/tomorrow" = {tomorrow.strftime('%Y-%m-%d')}
- "后天/day after tomorrow" = {(today + timedelta(days=2)).strftime('%Y-%m-%d')}
- "大后天" = {(today + timedelta(days=3)).strftime('%Y-%m-%d')}

Week day mapping - USE EXACT DATES:
- "下周一/next Monday" = {next_monday.strftime('%Y-%m-%d')}
- "周三/Wednesday" = {next_wednesday.strftime('%Y-%m-%d')}
- "下周五/next Friday" = {next_friday.strftime('%Y-%m-%d')}
- "周六/Saturday" = {next_saturday.strftime('%Y-%m-%d')}
- "周日/Sunday" = {next_sunday.strftime('%Y-%m-%d')}

CRITICAL - Weekend handling:
- "周末/weekend" = {weekend.strftime('%Y-%m-%d')} (Saturday)
- Always use {weekend.strftime('%Y-%m-%d')} for "周末" or "weekend"
- Do NOT calculate yourself, use the date I provided

Time of day:
- "早上/morning" = 09:00
- "下午/afternoon" = 14:00
- "晚上/night" = 19:00
- Default = 09:00

List selection:
1. "Work" - FIU/academic: teaching, research, student, 备课, 答疑
2. "Family" - Household: groceries, bills, 买菜, 家务, 和老婆
3. "Personal" - Default: gym, coding, 健身, 写代码

IMPORTANT: 
1. All output in English
2. Use EXACT dates provided above - do NOT calculate dates yourself
3. For "周末", MUST use {weekend.strftime('%Y-%m-%d')}

Return JSON only:
{{
  "title": "Title in English",
  "date": "YYYY-MM-DD",
  "time": "HH:MM",
  "list": "Work/Personal/Family",
  "notes": ""
}}

Example:
Input: "周末健身"
Output: {{"title": "Gym", "date": "{weekend.strftime('%Y-%m-%d')}", "time": "09:00", "list": "Personal", "notes": ""}}
"""

    url = 'https://api.openai.com/v1/chat/completions'
    headers = {
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {API_KEY}'
    }
    
    data = {
        'model': 'gpt-4o-mini',
        'messages': [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': user_input}
        ],
        'temperature': 0.1,
        'max_tokens': 500
    }
    
    try:
        req = urllib.request.Request(
            url,
            data=json.dumps(data).encode('utf-8'),
            headers=headers
        )
        
        with urllib.request.urlopen(req, timeout=15) as response:
            result = json.loads(response.read().decode('utf-8'))
            content = result['choices'][0]['message']['content']
            
            content = content.strip()
            if content.startswith('```json'):
                content = content[7:]
            if content.startswith('```'):
                content = content[3:]
            if content.endswith('```'):
                content = content[:-3]
            content = content.strip()
            
            return json.loads(content)
            
    except Exception as e:
        return {'error': str(e)}

# ==================== Create Reminder ====================
def create_reminder(reminder_data):
    """Create reminder using AppleScript with dynamic list"""
    
    title = reminder_data.get('title', 'New reminder')
    date_str = reminder_data.get('date')
    time_str = reminder_data.get('time', '09:00')
    target_category = reminder_data.get('list', 'Personal')
    notes = reminder_data.get('notes', '')
    
    # Clean strings for AppleScript
    title = title.replace('"', "'").replace('\\', '')
    notes = notes.replace('"', "'").replace('\\', '')
    
    if not date_str:
        return False, "Date parsing failed"
    
    # Get available lists
    available_lists = get_available_reminder_lists()
    if not available_lists:
        return False, "No reminder lists found"
    
    actual_list = find_best_reminder_list(target_category, available_lists)
    
    # Convert to AppleScript date format
    due_datetime = f"{date_str} {time_str}:00"
    due_date = datetime.strptime(due_datetime, '%Y-%m-%d %H:%M:%S')
    due_str = due_date.strftime('%A, %B %d, %Y at %I:%M:%S %p')
    
    # Build AppleScript with conditional properties
    if notes:
        applescript = f'''
tell application "Reminders"
    tell list "{actual_list}"
        make new reminder with properties {{name:"{title}", due date:date "{due_str}", body:"{notes}"}}
    end tell
end tell
'''
    else:
        applescript = f'''
tell application "Reminders"
    tell list "{actual_list}"
        make new reminder with properties {{name:"{title}", due date:date "{due_str}"}}
    end tell
end tell
'''
    
    try:
        result = subprocess.run(
            ['osascript', '-e', applescript],
            check=True,
            capture_output=True,
            text=True
        )
        reminder_data['actual_list'] = actual_list
        return True, None
    except subprocess.CalledProcessError as e:
        error_msg = e.stderr if e.stderr else str(e)
        return False, error_msg

# ==================== Main Function ====================
def main():
    if not check_api_key():
        sys.exit(1)

    if len(sys.argv) < 2:
        print("❌ Please provide input")
        sys.exit(1)
    
    user_input = sys.argv[1]
    
    parsed_data = parse_with_ai(user_input)
    
    if 'error' in parsed_data:
        print(f"❌ Parsing failed\n\nError: {parsed_data['error']}")
        sys.exit(1)
    
    success, error = create_reminder(parsed_data)
    
    if success:
        title = parsed_data.get('title', '')
        date = parsed_data.get('date', '')
        time = parsed_data.get('time', '09:00')
        actual_list = parsed_data.get('actual_list', '')
        notes = parsed_data.get('notes', '')
        target_category = parsed_data.get('list', 'Personal')
        
        result = "✅ Reminder created successfully\n\n"
        result += f"📝 {title}\n"
        result += f"📅 {date}\n"
        result += f"🕐 Due: {time}\n"
        result += f"📋 List: {actual_list}"
        
        if actual_list.lower() != target_category.lower():
            result += f" (matched from '{target_category}')"
        
        result += "\n"
        
        if notes:
            result += f"📝 Notes: {notes}\n"
        
        result += "\n💡 Please verify in Reminders app"
        
        print(result)
    else:
        print(f"❌ Failed to create reminder\n\n{error}")
        sys.exit(1)

if __name__ == '__main__':
    main()
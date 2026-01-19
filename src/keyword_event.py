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

def get_available_calendars():
    """Get list of all available calendars"""
    jxa_script = """
var app = Application('Calendar');
var calendars = app.calendars();
var result = [];
for (var i = 0; i < calendars.length; i++) {
    result.push(calendars[i].name());
}
JSON.stringify(result);
"""
    try:
        result = subprocess.run(
            ['osascript', '-l', 'JavaScript', '-e', jxa_script],
            check=True,
            capture_output=True,
            text=True
        )
        return json.loads(result.stdout.strip())
    except:
        return []

def find_best_calendar(available_calendars):
    """Find the best calendar to use based on priority"""
    preferred_names = ['Work', 'work', 'Personal', 'personal', 'Calendar', 'calendar']
    
    # Try exact/case-insensitive matches
    for preferred in preferred_names:
        for cal in available_calendars:
            if cal.lower() == preferred.lower():
                return cal
    
    # Filter out system calendars
    system_calendars = ['Birthdays', 'US Holidays', 'Holidays', 'Siri Suggestions']
    for cal in available_calendars:
        if cal not in system_calendars:
            return cal
    
    # Last resort
    return available_calendars[0] if available_calendars else None

# ==================== AI Parsing ====================
def parse_with_ai(user_input):
    """Parse user input with OpenAI API"""
    
    today = datetime.now()
    tomorrow = today + timedelta(days=1)
    weekday = today.strftime('%A')
    
    # Calculate dates
    next_monday = get_next_weekday(0)
    next_wednesday = get_this_or_next_weekday(2)
    next_friday = get_next_weekday(4)
    next_saturday = get_next_weekday(5)
    next_sunday = get_next_weekday(6)
    weekend = get_weekend_date()
    
    # Calculate end of this month
    next_month = (today.replace(day=1) + timedelta(days=32)).replace(day=1)
    end_of_month = next_month - timedelta(days=1)
    end_of_month_str = end_of_month.strftime('%Y-%m-%d')

    # Calculate end of this week  
    end_of_week = today + timedelta(days=6 - today.weekday())
    end_of_week_str = end_of_week.strftime('%Y-%m-%d')
    
    system_prompt = f"""You are a calendar event parsing assistant. Convert user's natural language (Chinese or English) into structured JSON.
    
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
    
    Time of day:
    - "早上/morning" = 09:00
    - "上午/late morning" = 10:00
    - "中午/noon" = 12:00
    - "下午/afternoon" = 14:00 (or 15:00 for "下午3点")
    - "傍晚/evening" = 18:00
    - "晚上/night" = 19:00
    
    Duration:
    - "3点开会" → duration: 60
    - "2-4点会议" → time: "14:00", duration: 120
    - "全天/all day" → time: null, duration: 1440
    
    RECURRENCE PATTERNS:
    
    Daily: "每天" / "每日" / "every day" / "daily" → "daily"
    Weekly: "每周" / "每星期" / "every week" / "weekly" → "weekly"
    Monthly: "每月" / "每个月" / "every month" / "monthly" → "monthly"
    Weekdays: "工作日" / "周一到周五" / "weekdays" → "weekdays"
    
    Time-limited recurrence:
    - "这个月每周X" → recurrence_end: "{end_of_month_str}"
    - "本周每天" → recurrence_end: "{end_of_week_str}"
    
    No recurrence:
    - If no repeat keywords → recurrence: null, recurrence_end: null
    
    CRITICAL RULES FOR DATES:
    Today: {today.strftime('%Y-%m-%d (%A)')}
    - "每周五" → date: {next_friday.strftime('%Y-%m-%d')} (MUST be Friday)
    - "每周一" → date: {next_monday.strftime('%Y-%m-%d')} (MUST be Monday)
    - "周末" → date: {weekend.strftime('%Y-%m-%d')} (MUST be Saturday)
    DO NOT calculate dates yourself - use the exact dates provided above.
    
    Return JSON only (all fields required):
    {{
      "title": "Event title in English",
      "date": "YYYY-MM-DD",
      "time": "HH:MM or null",
      "duration": 60,
      "recurrence": "daily/weekly/monthly/weekdays or null",
      "recurrence_end": "YYYY-MM-DD or null",
      "location": "",
      "notes": ""
    }}
    
    Examples:
    
    1. Weekly recurring (no end):
      Input: "每周五下午5点meeting"
      Output: {{"title": "Meeting", "date": "{next_friday.strftime('%Y-%m-%d')}", "time": "17:00", "duration": 60, "recurrence": "weekly", "recurrence_end": null, "location": "", "notes": ""}}
    
      Input: "every Friday 5pm meeting"
      Output: {{"title": "Meeting", "date": "{next_friday.strftime('%Y-%m-%d')}", "time": "17:00", "duration": 60, "recurrence": "weekly", "recurrence_end": null, "location": "", "notes": ""}}
    
    2. Weekly recurring (with end date):
      Input: "这个月每周五下午5点meeting"
      Output: {{"title": "Meeting", "date": "{next_friday.strftime('%Y-%m-%d')}", "time": "17:00", "duration": 60, "recurrence": "weekly", "recurrence_end": "{end_of_month_str}", "location": "", "notes": ""}}
    
    3. Daily recurring:
      Input: "每天早上9点运动"
      Output: {{"title": "Exercise", "date": "{tomorrow.strftime('%Y-%m-%d')}", "time": "09:00", "duration": 60, "recurrence": "daily", "recurrence_end": null, "location": "", "notes": ""}}
    
    4. Different weekday:
      Input: "每周一上午9点站会"
      Output: {{"title": "Standup", "date": "{next_monday.strftime('%Y-%m-%d')}", "time": "09:00", "duration": 60, "recurrence": "weekly", "recurrence_end": null, "location": "", "notes": ""}}
    
    5. Single event (no recurrence):
      Input: "明天3点开会"
      Output: {{"title": "Meeting", "date": "{tomorrow.strftime('%Y-%m-%d')}", "time": "15:00", "duration": 60, "recurrence": null, "recurrence_end": null, "location": "", "notes": ""}}
    
    6. All-day event:
      Input: "周末团建"
      Output: {{"title": "Team building", "date": "{weekend.strftime('%Y-%m-%d')}", "time": null, "duration": 1440, "recurrence": null, "recurrence_end": null, "location": "", "notes": ""}}
    
    7. With location:
      Input: "明天2点在星巴克开会"
      Output: {{"title": "Meeting", "date": "{tomorrow.strftime('%Y-%m-%d')}", "time": "14:00", "duration": 60, "recurrence": null, "recurrence_end": null, "location": "Starbucks", "notes": ""}}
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

# ==================== Create Calendar Event ====================
def create_calendar_event(event_data):
    """Create calendar event using AppleScript with recurrence support"""
    
    title = event_data.get('title', 'New event')
    date_str = event_data.get('date')

    time_str = event_data.get('time')
    duration = event_data.get('duration', 60)
    location = event_data.get('location', '')
    notes = event_data.get('notes', '')
    recurrence = event_data.get('recurrence')
    recurrence_end = event_data.get('recurrence_end')
    
    # Clean strings
    title = title.replace('"', "'").replace('\\', '')
    location = location.replace('"', "'").replace('\\', '')
    notes = notes.replace('"', "'").replace('\\', '')
    
    if not date_str:
        return False, "Date parsing failed", None
    
    # Get available calendars
    available_calendars = get_available_calendars()
    if not available_calendars:
        return False, "No calendars found", None
    
    target_calendar = find_best_calendar(available_calendars)
    if not target_calendar:
        return False, "Could not determine target calendar", None
    
    try:
        # Calculate dates
        if time_str:
            start_datetime = f"{date_str} {time_str}:00"
            start = datetime.strptime(start_datetime, '%Y-%m-%d %H:%M:%S')
            end = start + timedelta(minutes=duration)
            start_str = start.strftime('%A, %B %d, %Y at %I:%M:%S %p')
            end_str = end.strftime('%A, %B %d, %Y at %I:%M:%S %p')
            is_allday = False
        else:
            start = datetime.strptime(f"{date_str} 00:00:00", '%Y-%m-%d %H:%M:%S')
            start_str = start.strftime('%A, %B %d, %Y at 12:00:00 AM')
            end_str = start.strftime('%A, %B %d, %Y at 11:59:59 PM')
            is_allday = True
        
        # Build base properties
        props = [f'summary:"{title}"', f'start date:date "{start_str}"', f'end date:date "{end_str}"']
        
        if is_allday:
            props.append('allday event:true')
        if location:
            props.append(f'location:"{location}"')
        if notes:
            props.append(f'description:"{notes}"')
        
        # Add recurrence if specified
        if recurrence:
            rrule_map = {
                'daily': 'FREQ=DAILY',
                'weekly': 'FREQ=WEEKLY',
                'monthly': 'FREQ=MONTHLY',
                'weekdays': 'FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR'
            }
            rrule = rrule_map.get(recurrence)
            if rrule:
                # Add end date if specified
                if recurrence_end:
                    # Convert YYYY-MM-DD to YYYYMMDD format
                    end_date = recurrence_end.replace('-', '')
                    rrule += f';UNTIL={end_date}'
                props.append(f'recurrence:"{rrule}"')
        
        props_str = ', '.join(props)
        
        # Build AppleScript - create event with all properties at once
        applescript = f'''
tell application "Calendar"
    tell calendar "{target_calendar}"
        make new event with properties {{{props_str}}}
    end tell
end tell
'''
        
        result = subprocess.run(
            ['osascript', '-e', applescript],
            check=True,
            capture_output=True,
            text=True
        )
        
        event_data['calendar'] = target_calendar
        return True, None, event_data
        
    except subprocess.CalledProcessError as e:
        error_msg = e.stderr if e.stderr else str(e)
        return False, error_msg, event_data
    except Exception as e:
        return False, str(e), event_data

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
    
    success, error, data = create_calendar_event(parsed_data)
    
    if success:
        title = data.get('title', '')
        date = data.get('date', '')
        time = data.get('time')
        location = data.get('location', '')
        calendar = data.get('calendar', '')
        notes = data.get('notes', '')
        recurrence = data.get('recurrence')
        
        result = "✅ Event created successfully\n\n"
        result += f"📅 {title}\n"
        
        if time:
            duration = data.get('duration', 60)
            start_dt = datetime.strptime(f"{date} {time}:00", '%Y-%m-%d %H:%M:%S')
            end_dt = start_dt + timedelta(minutes=duration)
            result += f"🕐 {date} {time} - {end_dt.strftime('%H:%M')}\n"
            result += f"⏱️ Duration: {duration} min\n"
        else:
            result += f"🕐 {date} (All day)\n"
        
        if recurrence:
            recurrence_display = {
                'daily': 'Daily',
                'weekly': 'Weekly',
                'monthly': 'Monthly',
                'weekdays': 'Weekdays (Mon-Fri)'
            }
            rec_text = recurrence_display.get(recurrence, recurrence)
            result += f"🔁 Repeat: {rec_text}\n"
        
        result += f"📆 Calendar: {calendar}\n"
        
        if location:
            result += f"📍 Location: {location}\n"
        
        if notes:
            result += f"📝 Notes: {notes}\n"
        
        result += "\n💡 Please verify in Calendar app"
        
        print(result)

    else:
        print(f"❌ Failed to create event\n\n{error}")
        sys.exit(1)

if __name__ == '__main__':
    main()
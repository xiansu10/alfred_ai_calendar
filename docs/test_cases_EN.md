# AI Calendar - Test Cases

> Comprehensive test list for validating calendar event and reminder functionality

---

## Calendar Events Tests

### Basic Timed Events

**Test 1: Simple timed event (Chinese)**
- Input: `cal 明天下午3点开会`
- Expected:
  - Date: Tomorrow
  - Time: 15:00-16:00
  - Title: Meeting (English output)

**Test 2: Simple timed event (English)**
- Input: `cal tomorrow 3pm meeting`
- Expected:
  - Date: Tomorrow
  - Time: 15:00-16:00
  - Title: Meeting

**Test 3: Specified duration**
- Input: `cal tomorrow 2-4pm client meeting`
- Expected:
  - Date: Tomorrow
  - Time: 14:00-16:00 (120 minutes)
  - Title: Client meeting

---

### Relative Date Expressions

**Test 4: Day after tomorrow**
- Input: `cal day after tomorrow 7pm dinner`
- Expected:
  - Date: Day after tomorrow
  - Time: 19:00-20:00
  - Title: Dinner

**Test 5: Next Monday**
- Input: `cal next monday 10am team meeting`
- Expected:
  - Date: Next Monday
  - Time: 10:00-11:00
  - Title: Team meeting

**Test 6: Next Friday**
- Input: `cal next friday 2pm presentation`
- Expected:
  - Date: Next Friday
  - Time: 14:00-15:00
  - Title: Presentation

**Test 7: Specific date**
- Input: `cal january 25 3pm interview`
- Expected:
  - Date: January 25
  - Time: 15:00-16:00
  - Title: Interview

---

### All-Day Events

**Test 8: All-day event (explicit)**
- Input: `cal tomorrow all day vacation`
- Expected:
  - Date: Tomorrow
  - All-day: ✅
  - Title: Vacation

**Test 9: All-day event (no time specified)**
- Input: `cal january 30 business trip to Beijing`
- Expected:
  - Date: January 30
  - All-day: ✅
  - Title: Business trip
  - Location: Beijing

**Test 10: All-day event (weekday)**
- Input: `cal next wednesday all day training`
- Expected:
  - Date: Next Wednesday
  - All-day: ✅
  - Title: Training

---

### Events with Location

**Test 11: With location**
- Input: `cal tomorrow 3pm meet client at Starbucks`
- Expected:
  - Date: Tomorrow
  - Time: 15:00-16:00
  - Title: Meet with client
  - Location: Starbucks

**Test 12: Meeting room**
- Input: `cal day after tomorrow 2pm project discussion in Conference Room A`
- Expected:
  - Date: Day after tomorrow
  - Time: 14:00-15:00
  - Title: Project discussion
  - Location: Conference Room A

**Test 13: Mixed language input**
- Input: `cal tomorrow 3pm team meeting at office`
- Expected:
  - Date: Tomorrow
  - Time: 15:00-16:00
  - Title: Team meeting
  - Location: Office

---

## Reminder Tests

### Basic Reminders

**Test 14: Simple reminder**
- Input: `rem buy groceries tomorrow`
- Expected:
  - Date: Tomorrow
  - Time: 09:00 (default)
  - Title: Buy groceries
  - List: Family

**Test 15: Specified time**
- Input: `rem pick up package tomorrow 5pm`
- Expected:
  - Date: Tomorrow
  - Time: 17:00
  - Title: Pick up package
  - List: Personal

---

### Category Classification

**Test 16: Work category**
- Input: `rem prepare lesson plan next monday`
- Expected:
  - Title: Prepare lesson plan
  - List: Work ✅

**Test 17: Work category (academic keyword)**
- Input: `rem answer student questions wednesday`
- Expected:
  - Title: Answer student questions
  - List: Work ✅

**Test 18: Family category**
- Input: `rem buy furniture with wife this weekend`
- Expected:
  - Title: Buy furniture with wife
  - List: Family ✅

**Test 19: Family category (household)**
- Input: `rem pay utility bills tomorrow`
- Expected:
  - Title: Pay utility bills
  - List: Family ✅

**Test 20: Personal category (default)**
- Input: `rem go to gym next week`
- Expected:
  - Title: Gym
  - List: Personal ✅

**Test 21: Personal category (coding)**
- Input: `rem work on personal coding project this weekend`
- Expected:
  - Title: Code personal project
  - List: Personal ✅ (not Work!)

---

## Time Keyword Tests

**Test 22: Morning**
- Input: `cal tomorrow morning meeting`
- Expected: Time: 09:00

**Test 23: Noon**
- Input: `cal tomorrow noon lunch`
- Expected: Time: 12:00

**Test 24: Night**
- Input: `cal tomorrow night dinner party`
- Expected: Time: 19:00

---

## Special Character Tests

**Test 25: Special characters in title**
- Input: `cal tomorrow 3pm meeting with "Mr. Zhang"`
- Expected: Title should correctly handle quotes

**Test 26: Special characters in location**
- Input: `cal tomorrow meet at "The Usual Place"`
- Expected: Location should correctly handle quotes

---

## Recurring Event Tests

**Test 27: Daily recurrence**
- Input: `cal every day 9am exercise`
- Expected:
  - Recurrence: daily
  - Time: 09:00

**Test 28: Weekly recurrence**
- Input: `cal every friday 5pm weekly review`
- Expected:
  - Date: Next Friday
  - Recurrence: weekly
  - Time: 17:00

**Test 29: Monthly recurrence**
- Input: `cal every month 1st team meeting`
- Expected:
  - Recurrence: monthly

**Test 30: Weekdays only**
- Input: `cal weekdays 9am standup`
- Expected:
  - Recurrence: weekdays (Mon-Fri)
  - Time: 09:00

---

## Edge Cases

**Test 31: Weekend handling**
- Input: `cal this weekend team building`
- Expected:
  - Date: This Saturday (or next Saturday if today is Sunday)
  - All-day: ✅

**Test 32: Ambiguous time**
- Input: `cal tomorrow 3 meeting`
- Expected:
  - Time: 15:00 (afternoon assumed)

**Test 33: Very long title**
- Input: `cal tomorrow 2pm quarterly business review meeting with all department heads`
- Expected:
  - Title: Quarterly business review meeting with all department heads

---

## Test Results Summary

| Category | Total Tests | Pass | Fail |
|----------|-------------|------|------|
| Basic Timed Events | 3 | | |
| Relative Dates | 4 | | |
| All-Day Events | 3 | | |
| Location | 3 | | |
| Reminders | 8 | | |
| Time Keywords | 3 | | |
| Special Characters | 2 | | |
| Recurring Events | 4 | | |
| Edge Cases | 3 | | |
| **Total** | **33** | | |

---

*Test document version: v1.0 | Last updated: 2025-01-18*

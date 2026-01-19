# AI Calendar - Alfred Workflow 技术文档

## 📋 项目概述

基于 Alfred + OpenAI API 的智能日历/提醒助手，支持中英文自然语言输入，自动创建 macOS Calendar 事件和 Reminders 提醒。

---

## 🏗️ 系统架构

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
│  │  │ • 明天/后天  │ │ • 早上 09:00│ │ • daily/weekly     │  │  │
│  │  │ • 周一-周日  │ │ • 下午 14:00│ │ • monthly/weekdays │  │  │
│  │  │ • 周末      │ │ • 晚上 19:00│ │ • end date support │  │  │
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

## 📁 文件结构

```
AI Calendar Workflow/
├── keyword_event_v1.py      # 日历事件脚本
├── keyword_remind_v1.py     # 提醒事项脚本
├── icon.png                 # Workflow 图标
└── info.plist               # Alfred 配置文件
```

---

## 🔧 模块详解

### 1. Configuration (配置)

| 配置项 | 类型 | 说明 |
|--------|------|------|
| `OPENAI_API_KEY` | Environment Variable | OpenAI API 密钥，在 Alfred Workflow 设置中配置 |

### 2. Helper Functions (辅助函数)

| 函数 | 用途 | 两脚本共用 |
|------|------|-----------|
| `check_api_key()` | 验证 API Key 是否配置 | ✅ |
| `get_next_weekday(day)` | 获取下一个指定星期几的日期 | ✅ |
| `get_this_or_next_weekday(day)` | 获取本周或下周的星期几 | ✅ |
| `get_weekend_date()` | 智能获取周末日期 | ✅ |

### 3. AI Parsing (AI 解析)

**parse_with_ai(user_input)** - 核心解析函数

```python
# 输入示例
"明天下午3点开会"
"每周五下午5点meeting"
"周末买菜"

# 输出 JSON
{
  "title": "Meeting",
  "date": "2025-01-20",
  "time": "15:00",
  "duration": 60,           # 仅 event
  "recurrence": "weekly",   # 仅 event
  "recurrence_end": null,   # 仅 event
  "list": "Work",           # 仅 reminder
  "location": "",
  "notes": ""
}
```

**Prompt 设计要点:**
- 预计算所有日期，避免 AI 计算错误
- 明确的时间映射表
- 多语言示例（中英文）
- temperature=0.1 保证输出一致性

### 4. macOS Integration (系统集成)

#### Calendar.app

| 函数 | 技术 | 说明 |
|------|------|------|
| `get_available_calendars()` | JXA | 获取所有日历列表 |
| `find_best_calendar()` | Python | 优先级匹配日历 |
| `create_calendar_event()` | AppleScript | 创建事件（支持 RRULE） |

**日历优先级:** Work > Personal > Calendar > 其他（排除系统日历）

#### Reminders.app

| 函数 | 技术 | 说明 |
|------|------|------|
| `get_available_reminder_lists()` | AppleScript | 获取所有提醒列表 |
| `find_best_reminder_list()` | Python | 分类映射匹配 |
| `create_reminder()` | AppleScript | 创建提醒 |

**列表分类映射:**
- Work: FIU, Office, Tasks → 工作相关
- Family: Home, Shared → 家庭相关
- Personal: 默认 → 个人事项

---

## 🔄 数据流

```
User Input
    │
    ▼
┌─────────────────────┐
│  Natural Language   │  "明天下午3点在星巴克开会"
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Date/Time Calc    │  预计算: tomorrow = 2025-01-20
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
│  Calendar/List      │  自动选择最佳日历/列表
│  Auto-Selection     │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  AppleScript/JXA    │  创建事件/提醒
│  Execution          │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  User Feedback      │  ✅ 成功消息 + 详情
└─────────────────────┘
```

---

## 📊 功能对比

| 功能 | keyword_event_v1.py | keyword_remind_v1.py |
|------|---------------------|----------------------|
| 目标应用 | Calendar.app | Reminders.app |
| 时间指定 | 开始时间 + 持续时间 | 截止时间 |
| 全天事件 | ✅ 支持 | ❌ 不适用 |
| 重复事件 | ✅ RRULE 格式 | ❌ 不支持 |
| 位置信息 | ✅ 支持 | ❌ 不支持 |
| 分类/列表 | 自动选择日历 | 智能分类匹配 |
| 脚本技术 | JXA + AppleScript | AppleScript |

---

## 🚀 部署指南

### 1. 环境要求
- macOS 10.15+
- Python 3.x (系统自带)
- Alfred 4+ (Powerpack)
- OpenAI API Key

### 2. 安装步骤
1. 导入 Alfred Workflow
2. 设置环境变量 `OPENAI_API_KEY`
3. 授予 Calendar 和 Reminders 访问权限

### 3. 使用方法
```bash
# 创建日历事件
event 明天下午3点开会
event 每周五下午5点meeting
event 周末团建

# 创建提醒
remind 明天买菜
remind 周末健身
remind 下周一交报告
```

---

## 🔮 未来升级方向

### 短期优化
- [ ] 抽取共享函数到公共模块
- [ ] 添加配置文件支持
- [ ] 错误处理增强

### 功能扩展
- [ ] 支持修改/删除事件
- [ ] 支持查询日程
- [ ] 多语言输出选项
- [ ] Reminders 重复支持

### 架构改进
- [ ] 本地 LLM 支持 (Ollama)
- [ ] 缓存层减少 API 调用
- [ ] 日志系统

---

## 📝 版本历史

| 版本 | 日期 | 变更 |
|------|------|------|
| v1.0 | 2025-01 | 初始版本，完整功能 |

---

*文档最后更新: 2025-01-18*

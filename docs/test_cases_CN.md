Test 1: 简单定时事件（中文）
输入：event 明天下午3点开会
预期：
- 日期：2026-01-18（周日）
- 时间：15:00-16:00
- 标题：Meeting（英文）

Test 2: 简单定时事件（英文）
输入：event tomorrow 3pm meeting
预期：
- 日期：2026-01-18（周日）
- 时间：15:00-16:00
- 标题：Meeting

Test 3: 指定时长
输入：event 明天2-4点客户会议
预期：
- 日期：2026-01-18（周日）
- 时间：14:00-16:00（120分钟）
- 标题：Client meeting

Test 4: 后天
输入：event 后天晚上7点吃饭
预期：
- 日期：2026-01-19（周一）
- 时间：19:00-20:00
- 标题：Dinner

Test 5: 下周一
输入：event 下周一上午10点团队会议
预期：
- 日期：2026-01-19（周一）
- 时间：10:00-11:00
- 标题：Team meeting

Test 6: 下周五
输入：event 下周五下午2点演示
预期：
- 日期：2026-01-24（周五）
- 时间：14:00-15:00
- 标题：Presentation

Test 7: 具体日期
输入：event 1月25日下午3点面试
预期：
- 日期：2026-01-25（周六）
- 时间：15:00-16:00
- 标题：Interview

Test 8: 全天事件（明确说明）
输入：event 明天全天休假
预期：
- 日期：2026-01-18（周日）
- 全天：✅
- 标题：Vacation

Test 9: 全天事件（无时间）
输入：event 1月30日出差北京
预期：
- 日期：2026-01-30（周五）
- 全天：✅
- 标题：Business trip
- 地点：Beijing

Test 10: 全天事件（周几）
输入：event 下周三整天培训
预期：
- 日期：2026-01-21（周三）
- 全天：✅
- 标题：Training

Test 11: 带地点
输入：event 明天3点在星巴克和客户见面
预期：
- 日期：2026-01-18
- 时间：15:00-16:00
- 标题：Meet with client
- 地点：Starbucks

Test 12: 会议室
输入：event 后天下午2点在会议室A讨论项目
预期：
- 日期：2026-01-19
- 时间：14:00-15:00
- 标题：Project discussion
- 地点：Meeting room A

Test 13: 混合输入
输入：event 明天3pm team meeting在office
预期：
- 日期：2026-01-18
- 时间：15:00-16:00
- 标题：Team meeting
- 地点：Office

Test 14: 简单提醒
输入：remind 明天买菜
预期：
- 日期：2026-01-18
- 时间：09:00（默认）
- 标题：Buy groceries
- 列表：Family

Test 15: 指定时间
输入：remind 明天下午5点取快递
预期：
- 日期：2026-01-18
- 时间：17:00
- 标题：Pick up package
- 列表：Personal

Test 16: Work 分类
输入：remind 下周一备课
预期：
- 标题：Prepare lesson
- 列表：Work ✅

Test 17: Work 分类（FIU关键词）
输入：remind 周三给学生答疑
预期：
- 标题：Answer students questions
- 列表：Work ✅

Test 18: Family 分类
输入：remind 周末和老婆买家具
预期：
- 标题：Buy furniture with wife
- 列表：Family ✅

Test 19: Family 分类（家务）
输入：remind 明天交水电费
预期：
- 标题：Pay utility bills
- 列表：Family ✅

Test 20: Personal 分类（默认）
输入：remind 下周健身
预期：
- 标题：Gym
- 列表：Personal ✅

Test 21: Personal 分类（编程）
输入：remind 周末写代码
预期：
- 标题：Code personal project
- 列表：Personal ✅（不是Work！）

Test 22: 早上
输入：event 明天早上开会
预期：时间：09:00

Test 23: 中午
输入：event 明天中午吃饭
预期：时间：12:00

Test 24: 晚上
输入：event 明天晚上聚餐
预期：时间：19:00

Test 25: 名字中的特殊字符
输入：event 明天3点和"张总"开会
预期：标题应该正确处理引号

Test 26: 地点中的特殊字符
输入：event 明天在"老地方"见面
预期：地点应该正确处理引号
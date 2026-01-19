# AI Calendar - 部署指南

> 本指南适用于更换设备、重装系统后重新部署 AI Calendar Alfred Workflow

---

## 📋 前置要求

| 项目 | 要求 | 说明 |
|------|------|------|
| macOS | 10.15+ | 需要支持 AppleScript/JXA |
| Alfred | 4.0+ | 需要 Powerpack 许可证 |
| Python | 3.x | macOS 系统自带 |
| OpenAI API Key | 有效密钥 | 从 [platform.openai.com](https://platform.openai.com/api-keys) 获取 |

---

## 🚀 部署步骤

### Step 1: 安装 Alfred

如果新设备尚未安装 Alfred：

1. 访问 [alfredapp.com](https://www.alfredapp.com/) 下载 Alfred
2. 安装并启动 Alfred
3. 激活 **Powerpack** 许可证（Workflow 功能需要）

---

### Step 2: 导入 Workflow

**方法 A：从备份文件导入**

1. 找到备份的 `AI Calendar.alfredworkflow` 文件
2. **双击** 文件，Alfred 会自动弹出导入确认
3. 点击 **Import** 完成导入

**方法 B：从 iCloud/云盘同步**

如果你使用 Alfred 的云同步功能：

1. 打开 **Alfred Preferences** → **Advanced**
2. 点击 **Set sync folder...**
3. 选择之前同步的文件夹（如 iCloud Drive）
4. Workflow 会自动同步

---

### Step 3: 配置 API Key

这是最关键的一步，**每次重新部署都需要配置**：

1. 打开 **Alfred Preferences** (快捷键 `⌘ + ,`)
2. 点击 **Workflows** 标签
3. 在左侧列表选择 **AI Calendar**
4. 点击右上角的 **[x]** 图标（Environment Variables）
5. 添加变量：

| Name | Value |
|------|-------|
| `OPENAI_API_KEY` | `sk-xxxxxxxxxxxxxxxx` (你的 API Key) |

6. 点击 **Save**

![配置示意](https://i.imgur.com/placeholder.png)

> ⚠️ **安全提示**: API Key 仅存储在本地 Alfred 配置中，不会上传或分享

---

### Step 4: 授予系统权限

首次使用时，macOS 会请求以下权限：

#### 日历权限
1. 运行 `event 测试` 触发权限请求
2. 系统弹出 **"Alfred 想要访问您的日历"**
3. 点击 **OK** 允许

#### 提醒事项权限
1. 运行 `remind 测试` 触发权限请求
2. 系统弹出 **"Alfred 想要访问您的提醒事项"**
3. 点击 **OK** 允许

#### 手动检查权限（如果弹窗未出现）

1. 打开 **系统设置** → **隐私与安全性**
2. 点击 **日历** → 确保 **Alfred** 已勾选
3. 点击 **提醒事项** → 确保 **Alfred** 已勾选
4. 点击 **自动化** → 展开 **Alfred** → 确保 **日历** 和 **提醒事项** 已勾选

---

### Step 5: 验证安装

运行以下测试命令确认功能正常：

```bash
# 测试日历事件创建
event 明天下午3点测试事件

# 测试提醒事项创建
remind 明天测试提醒
```

**预期结果：**
- ✅ 显示成功消息
- ✅ 事件/提醒出现在对应 App 中

---

## 🔧 故障排除

### 问题 1: "API Key not configured"

**原因**: 环境变量未设置

**解决**:
1. Alfred Preferences → Workflows → AI Calendar
2. 点击右上角 [x] 图标
3. 确认 `OPENAI_API_KEY` 已正确填写

---

### 问题 2: "No calendars found" / "No reminder lists found"

**原因**: 系统权限未授予

**解决**:
1. 系统设置 → 隐私与安全性 → 日历/提醒事项
2. 勾选 Alfred
3. 可能需要重启 Alfred

---

### 问题 3: API 调用超时

**原因**: 网络问题或 API 服务不稳定

**解决**:
1. 检查网络连接
2. 确认 API Key 有效且有余额
3. 稍后重试

---

### 问题 4: 日期解析错误

**原因**: AI 模型返回异常

**解决**:
1. 尝试更明确的表达，如 "1月20日下午3点" 而非 "后天下午"
2. 使用英文输入测试: "tomorrow 3pm meeting"

---

## 📦 备份建议

为了方便未来迁移，建议备份以下内容：

| 备份项 | 位置/方法 | 说明 |
|--------|-----------|------|
| Workflow 文件 | 右键 Export → 保存 `.alfredworkflow` | 包含所有脚本和配置 |
| API Key | 安全的密码管理器 | **不要**存在明文文件中 |
| Alfred Sync | Alfred Preferences → Advanced → Set sync folder | 可选，自动同步所有 Workflows |

---

## 📝 快速参考卡片

```
┌─────────────────────────────────────────────────────┐
│              AI Calendar 快速参考                    │
├─────────────────────────────────────────────────────┤
│                                                     │
│  📅 创建日历事件                                     │
│  ─────────────────                                  │
│  event 明天下午3点开会                                 │
│  event 周五晚上7点聚餐在海底捞                         │
│  event 每周一上午9点站会                               │
│  event 1月25日全天休假                                 │
│                                                     │
│  🔔 创建提醒事项                                     │
│  ─────────────────                                  │
│  remind 明天买菜                                        │
│  remind 下周一交报告                                    │
│  remind 周末健身                                        │
│                                                     │
│  ⏰ 时间关键词                                       │
│  ─────────────────                                  │
│  早上 = 09:00    下午 = 14:00    晚上 = 19:00       │
│  明天 / 后天 / 大后天 / 周末 / 下周X                 │
│                                                     │
│  🔁 重复事件 (仅日历)                                │
│  ─────────────────                                  │
│  每天 / 每周 / 每月 / 工作日                         │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

## 🆘 获取帮助

如果遇到本指南未涵盖的问题：

1. 检查 Alfred 的 Debug 模式（Workflows → 右下角 🐞 图标）
2. 查看 OpenAI API 状态: [status.openai.com](https://status.openai.com)
3. 确认 API Key 余额: [platform.openai.com/usage](https://platform.openai.com/usage)

---

*文档版本: v1.0 | 最后更新: 2025-01-18*

# 🎙️ 语音记账机器人

一个基于 Python 的语音记账应用，支持语音输入、自然语言解析、自动写入 Notion 数据库。

## ✨ 功能特性

- **语音输入**：支持中文语音录入，使用 OpenAI Whisper 进行语音识别
- **智能解析**：调用 DeepSeek 大模型，将自然语言转换为结构化账单
- **自动入库**：将账单数据写入 Notion 数据库
- **字段校验**：自动校验分类、账户等字段的有效性
- **多种模式**：支持语音模式、文本模式、测试模式

## 📦 安装

### 1. 克隆项目

```bash
cd voice_ledger
```

### 2. 创建虚拟环境（推荐）

```bash
python -m venv venv
source venv/bin/activate  # macOS/Linux
# 或 venv\Scripts\activate  # Windows
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 安装 FFmpeg（Whisper 依赖）

```bash
# macOS
brew install ffmpeg

# Ubuntu/Debian
sudo apt install ffmpeg

# Windows
# 下载 https://ffmpeg.org/download.html 并添加到 PATH
```

## ⚙️ 配置

### 1. 创建配置文件

```bash
cp .env.example .env
```

### 2. 编辑 `.env` 文件

```env
# DeepSeek API 配置
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

# Notion API 配置
NOTION_TOKEN=your_notion_integration_token_here
NOTION_DATABASE_ID=your_notion_database_id_here

# Whisper 模型配置
WHISPER_MODEL=base
```

### 3. 获取 API 密钥

#### DeepSeek API Key
1. 访问 [DeepSeek 开放平台](https://platform.deepseek.com/)
2. 注册并创建 API Key

#### Notion Integration Token
1. 访问 [Notion Developers](https://www.notion.so/my-integrations)
2. 创建新的 Integration
3. 复制 Internal Integration Token
4. 在 Notion 数据库页面，点击右上角 `...` → `Add connections` → 选择你的 Integration

#### Notion Database ID
1. 打开你的 Notion 记账数据库
2. 复制 URL 中的数据库 ID
   - URL 格式：`https://www.notion.so/xxx?v=yyy`
   - 数据库 ID 是 `xxx` 部分（32位字符）

## 🚀 使用方法

### 语音模式（默认）

```bash
python main.py
```

程序会录制 10 秒音频，然后自动识别并记账。

### 文本模式

```bash
python main.py --text
# 或
python main.py -t
```

手动输入记账内容，适合测试或无麦克风环境。

### 测试模式

```bash
python main.py --test
```

使用预设的测试文本进行测试。

## 📝 使用示例

### 语音/文本输入示例

```
今天在亲情卡买了洗脸巾，11块钱
昨天吃外卖花了35元
前天买了水果，微信支付，28.5元
```

### 解析输出示例

```json
{
  "date": "2025-12-09",
  "category": "支出",
  "primary_class": "日用消耗",
  "secondary_class": "洗脸巾",
  "account": "亲情卡",
  "amount": 11.00,
  "notes": "洗脸巾"
}
```

## 📁 项目结构

```
voice_ledger/
├── main.py                 # 程序入口
├── config.py               # 配置管理
├── requirements.txt        # 依赖列表
├── .env.example            # 环境变量模板
├── README.md               # 使用文档
│
├── audio/                  # 音频处理模块
│   ├── __init__.py
│   ├── recorder.py         # 麦克风录音
│   └── stt_whisper.py      # Whisper 语音识别
│
├── llm/                    # 大模型模块
│   ├── __init__.py
│   └── deepseek_parser.py  # DeepSeek 解析
│
├── notion/                 # Notion API 模块
│   ├── __init__.py
│   ├── notion_client.py    # API 客户端
│   └── notion_writer.py    # 账单写入
│
└── utils/                  # 工具模块
    ├── __init__.py
    ├── date_parser.py      # 日期解析
    ├── validator.py        # 数据校验
    └── mappings.py         # 字段映射
```

## 🗄️ Notion 数据库字段

| 字段名 | 类型 | 说明 |
|--------|------|------|
| 分类 | Select | 支出/收入 |
| 大项 | Select | 一级分类（日用消耗、食材饮品等） |
| 小项 | Select | 二级分类（洗脸巾、水果等） |
| 账户 | Select | 支付账户（亲情卡、微信等） |
| 收支日期 | Date | 消费日期 |
| 金额 | Number | 消费金额 |
| 备注 | Rich Text | 备注信息 |

## ❓ 常见问题

### Q: Whisper 安装失败？
A: 确保已安装 FFmpeg，并尝试：
```bash
pip install torch torchvision torchaudio
pip install openai-whisper
```

### Q: 录音没有声音？
A: 检查麦克风权限，macOS 需要在系统偏好设置中授权。

### Q: Notion 写入失败？
A: 检查：
1. Integration 是否已连接到数据库
2. 数据库 ID 是否正确
3. 字段名称是否与代码一致

## 📄 License

MIT License

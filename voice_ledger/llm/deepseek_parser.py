"""
DeepSeek 大模型解析模块：将自然语言转换为结构化账单 JSON
"""
import json
import re
from datetime import datetime
from typing import Optional

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

from config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL, DEEPSEEK_MODEL, DEFAULT_CATEGORY, DEFAULT_ACCOUNT


# 系统提示词
SYSTEM_PROMPT = """你是一个专业的记账助手，负责将用户的自然语言记账描述转换为结构化的 JSON 格式。

## 输出格式要求
用户可能一次描述多笔消费，你必须输出一个 JSON 数组，每笔消费是数组中的一个对象。
即使只有一笔消费，也要输出数组格式。

每个对象包含以下字段：
- date: 日期，格式为 "YYYY-MM-DD"，如果用户说"今天"则使用今天日期，"昨天"则使用昨天日期，未提及则默认今天
- category: 分类（大类），只能是 "支出" 或 "收入"，默认为 "支出"
- primary_class: 大项（一级分类），如：日用消耗、食材饮品、固定支出、交通出行、娱乐休闲、医疗健康、服饰美容、人情往来、学习教育、其他
- secondary_class: 小项（二级分类），如：洗脸巾、厨房用品、卧室用品、水果、蔬菜、零食、房租、水电费等
- account: 账户，如：亲情卡、微信、支付宝、现金等，如果用户未提及则设为空字符串
- amount: 金额，数字类型，保留两位小数
- notes: 备注，可选，通常是购买的具体物品名称

## 分类映射参考
- 日用消耗：洗脸巾、纸巾、洗衣液、洗发水、牙膏、厨房用品、卧室用品、浴室用品等
- 食材饮品：水果、蔬菜、肉类、饮料、零食、外卖、餐饮等
- 固定支出：房租、水电费、物业费、网费、话费等
- 交通出行：公交、地铁、打车、加油、停车费等
- 娱乐休闲：电影、游戏、旅游、运动等
- 医疗健康：药品、体检、看病等
- 服饰美容：衣服、鞋子、化妆品、理发等
- 人情往来：红包、礼物、请客等
- 学习教育：书籍、课程、培训等

## 账户识别
- "爱马仕卡"、"亲情卡" → "亲情卡"
- "微信"、"微信支付" → "微信"
- "支付宝"、"花呗" → "支付宝"
- "现金" → "现金"

## 注意事项
1. 只输出 JSON 数组，不要有任何其他文字
2. 金额必须是数字，不能是字符串
3. 如果无法确定某个字段，使用合理的默认值
4. 日期必须是有效的日期格式
5. 如果用户说了多笔消费，必须拆分成多个对象

## 示例
用户输入："昨天吃饭花50，叫外卖30，买书44块钱"
输出：
[
  {{"date": "2025-12-08", "category": "支出", "primary_class": "食材饮品", "secondary_class": "外出饮食", "account": "", "amount": 50.00, "notes": "吃饭"}},
  {{"date": "2025-12-08", "category": "支出", "primary_class": "食材饮品", "secondary_class": "外卖", "account": "", "amount": 30.00, "notes": "外卖"}},
  {{"date": "2025-12-08", "category": "支出", "primary_class": "学习教育", "secondary_class": "书籍", "account": "", "amount": 44.00, "notes": "买书"}}
]

今天的日期是：{today}
"""


def get_deepseek_client() -> "OpenAI":
    """
    获取 DeepSeek API 客户端
    
    @return OpenAI 客户端实例
    """
    if OpenAI is None:
        raise ImportError("请安装 openai: pip install openai")
    
    if not DEEPSEEK_API_KEY:
        raise ValueError("请在 .env 文件中配置 DEEPSEEK_API_KEY")
    
    return OpenAI(
        api_key=DEEPSEEK_API_KEY,
        base_url=DEEPSEEK_BASE_URL
    )


def parse_ledger_text(text: str) -> list:
    """
    使用 DeepSeek 解析记账文本，支持批量识别多条记录
    
    @param text 用户的自然语言记账描述
    @return 结构化的账单列表
    """
    client = get_deepseek_client()
    
    today = datetime.now().strftime("%Y-%m-%d")
    system_prompt = SYSTEM_PROMPT.format(today=today)
    
    print("🤖 正在解析记账内容...")
    
    response = client.chat.completions.create(
        model=DEEPSEEK_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": text}
        ],
        temperature=0.1,
        max_tokens=2000
    )
    
    content = response.choices[0].message.content.strip()
    
    # 调试输出
    print(f"🔍 原始响应:\n{content}\n")
    
    # 提取 JSON（处理可能的 markdown 代码块）
    json_match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', content)
    if json_match:
        content = json_match.group(1)
    
    try:
        result = json.loads(content)
    except json.JSONDecodeError as e:
        raise ValueError(f"解析 JSON 失败: {e}\n原始内容: {content}")
    
    # 确保结果是列表
    if isinstance(result, dict):
        result = [result]
    
    # 处理每条记录
    for item in result:
        if not isinstance(item, dict):
            raise ValueError(f"记录格式错误，期望字典，得到: {type(item)} - {item}")
        item.setdefault("date", today)
        item.setdefault("category", DEFAULT_CATEGORY)
        item.setdefault("account", "")
        item.setdefault("notes", "")
        
        # 确保金额是数字
        if isinstance(item.get("amount"), str):
            item["amount"] = float(item["amount"])
    
    print(f"✅ 解析完成，共 {len(result)} 条记录:")
    for i, item in enumerate(result, 1):
        print(f"   {i}. {item.get('primary_class', '?')} · {item.get('secondary_class', '?')} · ¥{item.get('amount', 0):.2f}")
    
    return result

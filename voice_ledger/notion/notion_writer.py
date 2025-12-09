"""
Notion 账单写入模块
"""
from typing import Optional

from .notion_client import NotionClient
from utils.validator import LedgerValidator


# 大项映射：DeepSeek 输出 → Notion 选项名
PRIMARY_CLASS_MAP = {
    "固定支出": "🏡固定支出",
    "食材饮品": "食材饮品",
    "日用消耗": "🧻日用消耗",
    "购物消费": "🛍️购物消费",
    "娱乐支出": "💃🏻娱乐支出",
    "娱乐休闲": "💃🏻娱乐支出",
}

# 小项映射：DeepSeek 输出 → Notion 选项名
SECONDARY_CLASS_MAP = {
    "固定房租": "🏡固定房租",
    "房租": "🏡固定房租",
    "鞋帽包服": "👔鞋帽包服",
    "衣服": "👔鞋帽包服",
    "旅行支出": "🇬🇧旅行支出",
    "旅游": "🇬🇧旅行支出",
    "外出饮食": "🚶外出饮食",
    "餐饮": "🚶外出饮食",
    "厨房用品": "👩🏻‍🍳厨房用品",
    "浴室用品": "🛀浴室用品",
    "卧室用品": "🛏卧室用品",
    "外卖": "外卖",
}


class NotionWriter:
    """
    Notion 账单写入器
    """
    
    def __init__(self, client: NotionClient = None):
        """
        初始化写入器
        
        @param client Notion 客户端实例
        """
        self.client = client or NotionClient()
        self.validator = LedgerValidator(self.client)
    
    def map_primary_class(self, value: str) -> str:
        """
        映射大项到 Notion 选项名
        
        @param value 原始值
        @return Notion 选项名
        """
        # 先尝试直接匹配
        if value in PRIMARY_CLASS_MAP:
            return PRIMARY_CLASS_MAP[value]
        # 尝试模糊匹配
        for key, mapped in PRIMARY_CLASS_MAP.items():
            if key in value or value in key:
                return mapped
        # 返回原值
        return value
    
    def map_secondary_class(self, value: str) -> str:
        """
        映射小项到 Notion 选项名
        
        @param value 原始值
        @return Notion 选项名
        """
        # 先尝试直接匹配
        if value in SECONDARY_CLASS_MAP:
            return SECONDARY_CLASS_MAP[value]
        # 尝试模糊匹配
        for key, mapped in SECONDARY_CLASS_MAP.items():
            if key in value or value in key:
                return mapped
        # 返回原值
        return value
    
    def build_properties(self, ledger: dict) -> dict:
        """
        构建 Notion 页面属性
        
        @param ledger 账单字典
        @return Notion 属性格式的字典
        """
        # 映射大项和小项
        primary_class = self.map_primary_class(ledger["primary_class"])
        secondary_class = self.map_secondary_class(ledger["secondary_class"])
        
        properties = {
            # 分类是 title 类型
            "分类": {
                "title": [{"text": {"content": ledger["category"]}}]
            },
            "大项": {
                "select": {"name": primary_class}
            },
            "小项": {
                "select": {"name": secondary_class}
            },
            "收支日期": {
                "date": {"start": ledger["date"]}
            },
            "金额": {
                "number": ledger["amount"]
            }
        }
        
        # 账户是 relation 类型，暂时跳过（需要先查询账户数据库获取 page_id）
        # TODO: 如果需要支持账户，需要实现账户关联逻辑
        
        # 备注（如果有）
        if ledger.get("notes"):
            properties["备注"] = {
                "rich_text": [{"text": {"content": ledger["notes"]}}]
            }
        
        return properties
    
    def write_ledger(self, ledger: dict, validate: bool = False) -> dict:
        """
        将单条账单写入 Notion
        
        @param ledger 账单字典
        @param validate 是否进行校验（默认关闭，因为会自动映射）
        @return 创建的页面信息
        """
        # 校验账单（暂时关闭严格校验，因为映射会处理）
        if validate:
            is_valid, errors = self.validator.validate(ledger)
            if not is_valid:
                # 尝试修复
                ledger = self.validator.fix_ledger(ledger)
                is_valid, errors = self.validator.validate(ledger)
                if not is_valid:
                    raise ValueError(f"账单校验失败: {', '.join(errors)}")
        
        # 构建属性
        properties = self.build_properties(ledger)
        
        # 写入 Notion
        result = self.client.create_page(properties)
        
        return result
    
    def write_ledgers(self, ledgers: list) -> list:
        """
        批量写入多条账单到 Notion
        
        @param ledgers 账单列表
        @return 创建的页面信息列表
        """
        results = []
        total = len(ledgers)
        
        print(f"📤 正在写入 {total} 条记录到 Notion...")
        
        for i, ledger in enumerate(ledgers, 1):
            try:
                result = self.write_ledger(ledger)
                results.append({"success": True, "ledger": ledger, "result": result})
                print(f"   ✅ [{i}/{total}] {ledger['date']} · {ledger['primary_class']} · "
                      f"{ledger['secondary_class']} · ¥{ledger['amount']:.2f}")
            except Exception as e:
                results.append({"success": False, "ledger": ledger, "error": str(e)})
                print(f"   ❌ [{i}/{total}] 写入失败: {e}")
        
        # 统计结果
        success_count = sum(1 for r in results if r["success"])
        print(f"\n📊 写入完成：成功 {success_count}/{total} 条")
        
        return results

"""
账单校验器：确保账单数据符合 Notion 数据库要求
"""
from typing import Tuple, List, Optional

from .mappings import VALID_CATEGORIES, ACCOUNT_MAPPINGS, DEFAULT_PRIMARY_CLASSES


class LedgerValidator:
    """
    账单校验器
    """
    
    def __init__(self, notion_client=None):
        """
        初始化校验器
        
        @param notion_client Notion 客户端（用于获取实时选项）
        """
        self.notion_client = notion_client
        self._cache = {}
    
    def get_valid_options(self, field_name: str) -> List[str]:
        """
        获取字段的有效选项
        
        @param field_name Notion 字段名
        @return 有效选项列表
        """
        if field_name in self._cache:
            return self._cache[field_name]
        
        if self.notion_client:
            try:
                options = self.notion_client.get_select_options(field_name)
                if options:
                    self._cache[field_name] = options
                    return options
            except Exception:
                pass
        
        # 返回默认值
        if field_name == "分类":
            return VALID_CATEGORIES
        elif field_name == "大项":
            return DEFAULT_PRIMARY_CLASSES
        
        return []
    
    def validate_category(self, category: str) -> Tuple[bool, Optional[str]]:
        """
        校验分类（大类）
        
        @param category 分类值
        @return (是否有效, 错误信息)
        """
        valid_options = self.get_valid_options("分类")
        if category in valid_options:
            return True, None
        return False, f"无效的分类: {category}，有效值: {valid_options}"
    
    def validate_primary_class(self, primary_class: str) -> Tuple[bool, Optional[str]]:
        """
        校验大项（一级分类）
        
        @param primary_class 大项值
        @return (是否有效, 错误信息)
        """
        valid_options = self.get_valid_options("大项")
        if not valid_options:
            return True, None  # 如果无法获取选项，跳过校验
        if primary_class in valid_options:
            return True, None
        return False, f"无效的大项: {primary_class}，有效值: {valid_options}"
    
    def validate_secondary_class(self, secondary_class: str) -> Tuple[bool, Optional[str]]:
        """
        校验小项（二级分类）
        
        @param secondary_class 小项值
        @return (是否有效, 错误信息)
        """
        valid_options = self.get_valid_options("小项")
        if not valid_options:
            return True, None  # 如果无法获取选项，跳过校验
        if secondary_class in valid_options:
            return True, None
        return False, f"无效的小项: {secondary_class}，有效值: {valid_options}"
    
    def validate_account(self, account: str) -> Tuple[bool, Optional[str]]:
        """
        校验账户
        
        @param account 账户值
        @return (是否有效, 错误信息)
        """
        if not account:
            return True, None
        
        valid_options = self.get_valid_options("账户")
        if not valid_options:
            return True, None
        if account in valid_options:
            return True, None
        return False, f"无效的账户: {account}，有效值: {valid_options}"
    
    def validate_amount(self, amount) -> Tuple[bool, Optional[str]]:
        """
        校验金额
        
        @param amount 金额值
        @return (是否有效, 错误信息)
        """
        try:
            amount = float(amount)
            if amount <= 0:
                return False, "金额必须大于0"
            return True, None
        except (TypeError, ValueError):
            return False, f"无效的金额: {amount}"
    
    def validate(self, ledger: dict) -> Tuple[bool, List[str]]:
        """
        校验完整账单
        
        @param ledger 账单字典
        @return (是否有效, 错误列表)
        """
        errors = []
        
        # 校验必填字段
        required_fields = ["category", "primary_class", "secondary_class", "amount", "date"]
        for field in required_fields:
            if field not in ledger or ledger[field] is None:
                errors.append(f"缺少必填字段: {field}")
        
        if errors:
            return False, errors
        
        # 校验各字段
        validators = [
            (self.validate_category, ledger.get("category")),
            (self.validate_primary_class, ledger.get("primary_class")),
            (self.validate_secondary_class, ledger.get("secondary_class")),
            (self.validate_account, ledger.get("account")),
            (self.validate_amount, ledger.get("amount")),
        ]
        
        for validator, value in validators:
            is_valid, error = validator(value)
            if not is_valid:
                errors.append(error)
        
        return len(errors) == 0, errors
    
    def fix_ledger(self, ledger: dict) -> dict:
        """
        尝试修复账单中的无效值
        
        @param ledger 账单字典
        @return 修复后的账单字典
        """
        fixed = ledger.copy()
        
        # 修复分类
        if fixed.get("category") not in VALID_CATEGORIES:
            fixed["category"] = "支出"
        
        # 修复账户
        account = fixed.get("account", "")
        if account in ACCOUNT_MAPPINGS:
            fixed["account"] = ACCOUNT_MAPPINGS[account]
        
        # 修复大项
        valid_primary = self.get_valid_options("大项")
        if valid_primary and fixed.get("primary_class") not in valid_primary:
            if "其他" in valid_primary:
                fixed["primary_class"] = "其他"
        
        # 修复小项
        valid_secondary = self.get_valid_options("小项")
        if valid_secondary and fixed.get("secondary_class") not in valid_secondary:
            if "其他" in valid_secondary:
                fixed["secondary_class"] = "其他"
        
        return fixed

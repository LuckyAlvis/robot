"""
Notion API 基础封装
"""
import json
import requests
from typing import Optional

from config import NOTION_TOKEN, NOTION_DATABASE_ID


class NotionClient:
    """
    Notion API 客户端
    """
    
    BASE_URL = "https://api.notion.com/v1"
    NOTION_VERSION = "2022-06-28"
    
    def __init__(self, token: str = None, database_id: str = None):
        """
        初始化 Notion 客户端
        
        @param token Notion Integration Token
        @param database_id Notion 数据库 ID
        """
        self.token = token or NOTION_TOKEN
        self.database_id = database_id or NOTION_DATABASE_ID
        
        if not self.token:
            raise ValueError("请在 .env 文件中配置 NOTION_TOKEN")
        if not self.database_id:
            raise ValueError("请在 .env 文件中配置 NOTION_DATABASE_ID")
        
        self.headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
            "Notion-Version": self.NOTION_VERSION
        }
    
    def get_database(self) -> dict:
        """
        获取数据库信息
        
        @return 数据库信息字典
        """
        url = f"{self.BASE_URL}/databases/{self.database_id}"
        response = requests.get(url, headers=self.headers)
        response.raise_for_status()
        return response.json()
    
    def get_database_properties(self) -> dict:
        """
        获取数据库属性（字段）信息
        
        @return 属性信息字典
        """
        db_info = self.get_database()
        return db_info.get("properties", {})
    
    def get_select_options(self, property_name: str) -> list:
        """
        获取指定 Select 字段的所有选项
        
        @param property_name 属性名称
        @return 选项列表
        """
        properties = self.get_database_properties()
        prop = properties.get(property_name, {})
        
        if prop.get("type") == "select":
            return [opt["name"] for opt in prop.get("select", {}).get("options", [])]
        elif prop.get("type") == "multi_select":
            return [opt["name"] for opt in prop.get("multi_select", {}).get("options", [])]
        
        return []
    
    def create_page(self, properties: dict) -> dict:
        """
        在数据库中创建新页面（记录）
        
        @param properties 页面属性
        @return 创建的页面信息
        """
        url = f"{self.BASE_URL}/pages"
        payload = {
            "parent": {"database_id": self.database_id},
            "properties": properties
        }
        
        response = requests.post(url, headers=self.headers, json=payload)
        if not response.ok:
            error_detail = response.json() if response.text else {}
            raise Exception(f"Notion API 错误: {response.status_code}\n{json.dumps(error_detail, ensure_ascii=False, indent=2)}")
        return response.json()
    
    def query_database(self, filter_obj: dict = None, sorts: list = None, 
                       page_size: int = 100) -> list:
        """
        查询数据库记录
        
        @param filter_obj 过滤条件
        @param sorts 排序条件
        @param page_size 每页数量
        @return 记录列表
        """
        url = f"{self.BASE_URL}/databases/{self.database_id}/query"
        payload = {"page_size": page_size}
        
        if filter_obj:
            payload["filter"] = filter_obj
        if sorts:
            payload["sorts"] = sorts
        
        response = requests.post(url, headers=self.headers, json=payload)
        response.raise_for_status()
        return response.json().get("results", [])

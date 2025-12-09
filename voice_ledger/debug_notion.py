#!/usr/bin/env python3
"""
调试脚本：查看 Notion 数据库结构
"""
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from notion.notion_client import NotionClient


def main():
    """
    打印 Notion 数据库的字段结构
    """
    print("=" * 60)
    print("🔍 Notion 数据库结构分析")
    print("=" * 60)
    
    try:
        client = NotionClient()
        properties = client.get_database_properties()
        
        print(f"\n📋 数据库共有 {len(properties)} 个字段:\n")
        
        for name, prop in properties.items():
            prop_type = prop.get("type", "unknown")
            print(f"  【{name}】 - 类型: {prop_type}")
            
            # 如果是 Select 类型，显示选项
            if prop_type == "select":
                options = prop.get("select", {}).get("options", [])
                if options:
                    opt_names = [opt["name"] for opt in options]
                    print(f"      选项: {opt_names}")
            elif prop_type == "multi_select":
                options = prop.get("multi_select", {}).get("options", [])
                if options:
                    opt_names = [opt["name"] for opt in options]
                    print(f"      选项: {opt_names}")
            elif prop_type == "relation":
                relation = prop.get("relation", {})
                print(f"      关联数据库: {relation.get('database_id', 'N/A')}")
            
            print()
        
        # 输出完整 JSON 供参考
        print("\n" + "=" * 60)
        print("📄 完整属性 JSON:")
        print("=" * 60)
        print(json.dumps(properties, ensure_ascii=False, indent=2))
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        raise


if __name__ == "__main__":
    main()

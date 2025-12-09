#!/usr/bin/env python3
"""
语音记账机器人 - 主程序入口

使用方法：
    python main.py              # 语音录入模式
    python main.py --text       # 文本输入模式
    python main.py --test       # 测试模式（使用示例文本）
"""
import os
import sys
import argparse

# 将项目根目录添加到 Python 路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import DEEPSEEK_API_KEY, NOTION_TOKEN, NOTION_DATABASE_ID


def check_config():
    """
    检查配置是否完整
    
    @return 配置是否有效
    """
    errors = []
    
    if not DEEPSEEK_API_KEY:
        errors.append("DEEPSEEK_API_KEY 未配置")
    if not NOTION_TOKEN:
        errors.append("NOTION_TOKEN 未配置")
    if not NOTION_DATABASE_ID:
        errors.append("NOTION_DATABASE_ID 未配置")
    
    if errors:
        print("❌ 配置错误:")
        for error in errors:
            print(f"   - {error}")
        print("\n请复制 .env.example 为 .env 并填写配置")
        return False
    
    return True


def voice_mode():
    """
    语音录入模式
    """
    from audio import record_audio, transcribe_audio
    from llm import parse_ledger_text
    from notion import NotionWriter
    
    print("=" * 50)
    print("🎙️  语音记账机器人")
    print("=" * 50)
    
    try:
        # 1. 录制音频
        audio_path = record_audio(duration=10)
        
        # 2. 语音转文字
        text = transcribe_audio(audio_path)
        
        if not text.strip():
            print("❌ 未识别到有效语音内容")
            return
        
        # 3. 解析账单（返回列表）
        ledgers = parse_ledger_text(text)
        
        # 4. 批量写入 Notion
        writer = NotionWriter()
        writer.write_ledgers(ledgers)
        
        # 清理临时文件
        if os.path.exists(audio_path):
            os.remove(audio_path)
            
    except KeyboardInterrupt:
        print("\n\n👋 已取消")
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        raise


def text_mode():
    """
    文本输入模式（支持批量记账）
    """
    from llm import parse_ledger_text
    from notion import NotionWriter
    
    print("=" * 50)
    print("⌨️  文本记账模式（支持一次输入多条）")
    print("=" * 50)
    print("示例：昨天吃饭花50，叫外卖30，买书44块钱")
    print("输入 'q' 或 'quit' 退出\n")
    
    writer = NotionWriter()
    
    while True:
        try:
            text = input("📝 请输入记账内容: ").strip()
            
            if text.lower() in ['q', 'quit', 'exit']:
                print("👋 再见!")
                break
            
            if not text:
                continue
            
            # 解析账单（返回列表）
            ledgers = parse_ledger_text(text)
            
            # 批量写入 Notion
            writer.write_ledgers(ledgers)
            print()
            
        except KeyboardInterrupt:
            print("\n\n👋 再见!")
            break
        except Exception as e:
            print(f"❌ 错误: {e}\n")


def test_mode():
    """
    测试模式（批量记账示例）
    """
    from llm import parse_ledger_text
    from notion import NotionWriter
    
    print("=" * 50)
    print("🧪 测试模式（批量记账）")
    print("=" * 50)
    
    # 测试文本 - 多条记录
    test_text = "昨天吃饭花50，叫外卖30，买书44块钱"
    print(f"测试文本: {test_text}\n")
    
    try:
        # 解析账单（返回列表）
        ledgers = parse_ledger_text(test_text)
        
        # 确认是否写入
        confirm = input("\n是否写入 Notion? (y/n): ").strip().lower()
        if confirm == 'y':
            writer = NotionWriter()
            writer.write_ledgers(ledgers)
        else:
            print("已取消写入")
            
    except Exception as e:
        print(f"❌ 错误: {e}")
        raise


def main():
    """
    主函数
    """
    parser = argparse.ArgumentParser(description="语音记账机器人")
    parser.add_argument("--text", "-t", action="store_true", help="文本输入模式")
    parser.add_argument("--test", action="store_true", help="测试模式")
    parser.add_argument("--voice", "-v", action="store_true", help="语音输入模式（默认）")
    
    args = parser.parse_args()
    
    # 检查配置
    if not check_config():
        sys.exit(1)
    
    # 选择模式
    if args.test:
        test_mode()
    elif args.text:
        text_mode()
    else:
        voice_mode()


if __name__ == "__main__":
    main()

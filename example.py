#!/usr/bin/env python3
"""
EPUB双语翻译工具使用示例
"""

import os
import sys
from pathlib import Path

# 添加项目根目录到Python路径
sys.path.insert(0, str(Path(__file__).parent))

from config import config
from epub_processor import EpubProcessor
from translator import GLMTranslator, TranslationTask
from cache_manager import CacheManager
import asyncio

async def example_usage():
    """示例使用方法"""
    
    # 1. 设置API密钥 (请替换为您的实际密钥)
    api_keys = [
        "your_glm_api_key_1",
        "your_glm_api_key_2", 
        "your_glm_api_key_3"
    ]
    
    # 或者通过环境变量设置
    # os.environ["GLM_API_KEYS"] = "key1,key2,key3"
    
    # 2. 初始化组件
    epub_processor = EpubProcessor()
    cache_manager = CacheManager()
    translator = GLMTranslator(api_keys)
    translation_task = TranslationTask(translator)
    
    # 3. 读取EPUB文件 (请将 'input.epub' 替换为实际文件路径)
    input_file = "input.epub"
    output_file = "output_bilingual.epub"
    
    if not Path(input_file).exists():
        print(f"❌ 输入文件不存在: {input_file}")
        print("请将您的EPUB文件重命名为 'input.epub' 或修改此脚本中的文件路径")
        return
    
    try:
        # 4. 读取和解析EPUB
        book = epub_processor.read_epub(input_file)
        text_items = epub_processor.extract_text_items(book)
        
        print(f"✅ 发现 {len(text_items)} 个章节")
        
        # 5. 翻译章节
        translated_items = []
        for i, item in enumerate(text_items[:2]):  # 仅翻译前2个章节作为示例
            print(f"🔄 翻译章节 {i+1}: {item['title']}")
            
            # 检查缓存
            cached_result = cache_manager.get_cached_chapter(item)
            if cached_result:
                print(f"📦 使用缓存: {item['title']}")
                translated_items.append(cached_result)
            else:
                # 翻译章节
                result = await translation_task.process_chapter(item)
                translated_items.append(result)
                
                # 保存到缓存
                cache_manager.save_chapter(result)
                print(f"✅ 完成: {item['title']}")
        
        # 6. 生成双语EPUB
        print("📚 生成双语EPUB文件...")
        epub_processor.create_bilingual_epub(book, translated_items, output_file)
        
        print(f"🎉 翻译完成！输出文件: {output_file}")
        
    except Exception as e:
        print(f"❌ 翻译失败: {e}")
        raise

def main():
    """主函数"""
    print("📚 EPUB双语翻译工具示例")
    print("=" * 50)
    
    # 检查是否设置了API密钥
    if not config.glm_api_keys:
        print("⚠️  请先设置GLM API密钥:")
        print("   方法1: 设置环境变量 GLM_API_KEYS='key1,key2,key3'")
        print("   方法2: 在config.yaml中配置api_keys")
        print("   方法3: 修改本脚本中的api_keys变量")
        return
    
    # 运行示例
    asyncio.run(example_usage())

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
测试翻译功能的独立脚本
"""
import asyncio
import logging
from translator import GLMTranslator
from config import config

# 设置日志
logging.basicConfig(level=logging.INFO)

async def test_translation():
    """测试翻译功能"""
    
    # 测试API密钥
    api_keys = config.glm_api_keys
    if not api_keys:
        print("❌ 没有配置API密钥")
        print("请在config.yaml中配置api_keys或设置环境变量GLM_API_KEYS")
        return
    
    print(f"🔑 使用 {len(api_keys)} 个API密钥")
    
    # 初始化翻译器
    translator = GLMTranslator(api_keys)
    
    # 测试单个翻译
    test_text = "EbookLib is a Python library for managing EPUB2/EPUB3."
    print(f"📝 测试文本: {test_text}")
    
    try:
        result = await translator.translate_text(test_text)
        print(f"✅ 翻译结果: {result}")
    except Exception as e:
        print(f"❌ 翻译失败: {e}")
        
    # 测试批量翻译
    test_paragraphs = [
        "About EbookLib",
        "EbookLib is a Python library for managing EPUB2/EPUB3.",
        "It's capable of reading and writing EPUB files programmatically.",
        "The API is designed to be as simple as possible.",
        "EbookLib supports covers, table of contents, spine, guide, metadata and etc."
    ]
    
    print(f"\n📚 测试批量翻译 ({len(test_paragraphs)} 个段落)")
    print("原文:")
    for i, para in enumerate(test_paragraphs, 1):
        print(f"  {i}. {para}")
    
    try:
        results = await translator.translate_paragraphs(test_paragraphs)
        print("\n译文:")
        for i, result in enumerate(results, 1):
            print(f"  {i}. {result}")
            
        # 统计翻译质量
        failed_count = len([r for r in results if r.startswith('[翻译失败]') or r.startswith('[解析失败]')])
        success_count = len(results) - failed_count
        print(f"\n📊 翻译统计: 成功 {success_count}/{len(results)}")
        
    except Exception as e:
        print(f"❌ 批量翻译失败: {e}")
    
    # 测试纯批量翻译（一次API调用）
    print(f"\n🚀 测试纯批量翻译模式")
    try:
        batch_results = await translator.translate_paragraphs_batch(test_paragraphs[:3])
        print("纯批量翻译结果:")
        for i, result in enumerate(batch_results, 1):
            print(f"  {i}. {result}")
    except Exception as e:
        print(f"❌ 纯批量翻译失败: {e}")

if __name__ == "__main__":
    asyncio.run(test_translation())
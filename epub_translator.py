#!/usr/bin/env python3
"""
EPUB双语翻译工具主程序
"""
import asyncio
import click
import logging
import sys
import os
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.progress import Progress, TaskID, SpinnerColumn, TextColumn, BarColumn, TimeRemainingColumn
from rich.table import Table
from rich.panel import Panel
from rich.logging import RichHandler

from config import config
from epub_processor import EpubProcessor
from translator import GLMTranslator, TranslationTask
from cache_manager import CacheManager, ProgressTracker


# 设置Rich控制台
console = Console()

# 设置日志
def setup_logging(verbose: bool = False):
    """设置日志系统"""
    level = logging.DEBUG if verbose else logging.INFO
    
    # 清除现有handlers
    for handler in logging.root.handlers[:]:
        logging.root.removeHandler(handler)
    
    # Rich日志handler
    rich_handler = RichHandler(console=console, rich_tracebacks=True)
    rich_handler.setFormatter(logging.Formatter(
        fmt="[%(name)s] %(message)s",
        datefmt="[%X]"
    ))
    
    logging.basicConfig(
        level=level,
        handlers=[rich_handler],
        force=True
    )


@click.command()
@click.argument('input_file', type=click.Path(path_type=Path), required=False)
@click.option('-o', '--output', type=click.Path(path_type=Path), 
              help='输出文件路径 (默认: input_bilingual.epub)')
@click.option('--keys', type=str, help='GLM API密钥，用逗号分隔')
@click.option('--concurrent', type=int, default=3, help='并发数量 (默认: 3)')
@click.option('--no-cache', is_flag=True, help='禁用缓存')
@click.option('--clear-cache', is_flag=True, help='清理缓存并退出')
@click.option('--cache-stats', is_flag=True, help='显示缓存统计并退出')
@click.option('-v', '--verbose', is_flag=True, help='详细日志输出')
@click.option('--config-file', type=click.Path(path_type=Path), 
              default='config.yaml', help='配置文件路径')
def main(input_file: Optional[Path], output: Optional[Path], keys: Optional[str], concurrent: int, 
         no_cache: bool, clear_cache: bool, cache_stats: bool, 
         verbose: bool, config_file: Path):
    """
    EPUB双语翻译工具
    
    将英文EPUB书籍翻译为中英对照版本。
    
    示例:
    
        python epub_translator.py book.epub -o book_bilingual.epub
        
        python epub_translator.py book.epub --keys key1,key2,key3 --concurrent 5
    """
    setup_logging(verbose)
    
    # 加载配置
    if config_file.exists():
        config.config_file = str(config_file)
        config.load_config()
    
    # 初始化缓存管理器
    cache_manager = CacheManager()
    
    # 处理缓存相关命令
    if clear_cache:
        cleared = cache_manager.clear_cache()
        console.print(f"✅ 已清理 {cleared} 个缓存文件", style="green")
        return
    
    if cache_stats:
        stats = cache_manager.get_cache_stats()
        display_cache_stats(stats)
        return
    
    # 验证输入文件
    if not input_file:
        console.print("❌ 请提供EPUB输入文件", style="red")
        console.print("使用 --help 查看帮助信息", style="yellow")
        sys.exit(1)
    
    if not input_file.exists():
        console.print(f"❌ 输入文件不存在: {input_file}", style="red")
        sys.exit(1)
    
    if input_file.suffix.lower() != '.epub':
        console.print("❌ 输入文件必须是EPUB格式", style="red")
        sys.exit(1)
    
    # 设置输出文件
    if not output:
        output = input_file.parent / f"{input_file.stem}_bilingual.epub"
    
    # 获取API密钥
    api_keys = []
    if keys:
        # 如果通过命令行参数提供，仍然支持逗号分隔的格式
        api_keys = [key.strip() for key in keys.split(',')]
    else:
        # 直接使用配置文件中的YAML数组
        api_keys = config.glm_api_keys
    
    if not api_keys:
        console.print("❌ 请提供GLM API密钥", style="red")
        console.print("可以通过 --keys 参数或设置 GLM_API_KEYS 环境变量", style="yellow")
        sys.exit(1)
    
    # 显示启动信息
    display_start_info(input_file, output, api_keys, concurrent)
    
    # 运行翻译任务
    try:
        asyncio.run(translate_epub(
            input_file, output, api_keys, concurrent, not no_cache, cache_manager
        ))
    except KeyboardInterrupt:
        console.print("\\n⚠️  翻译被用户中断", style="yellow")
        sys.exit(1)
    except Exception as e:
        console.print(f"\\n❌ 翻译失败: {e}", style="red")
        if verbose:
            console.print_exception()
        sys.exit(1)


def display_start_info(input_file: Path, output: Path, api_keys: list, concurrent: int):
    """显示启动信息"""
    info_table = Table(show_header=False, box=None)
    info_table.add_row("📚 输入文件:", str(input_file))
    info_table.add_row("📖 输出文件:", str(output))
    info_table.add_row("🔑 API密钥数量:", str(len(api_keys)))
    info_table.add_row("⚡ 并发数:", str(concurrent))
    
    console.print(Panel(info_table, title="🚀 EPUB双语翻译工具", border_style="blue"))


def display_cache_stats(stats: dict):
    """显示缓存统计"""
    stats_table = Table(title="📊 缓存统计信息")
    stats_table.add_column("项目", style="cyan")
    stats_table.add_column("数值", style="yellow")
    
    stats_table.add_row("总缓存项", str(stats['total_items']))
    stats_table.add_row("章节缓存", str(stats['chapter_count']))
    stats_table.add_row("段落缓存", str(stats['translation_count']))
    stats_table.add_row("总大小", f"{stats['total_size_mb']} MB")
    
    console.print(stats_table)


async def translate_epub(input_file: Path, output: Path, api_keys: list, 
                        concurrent: int, use_cache: bool, cache_manager: CacheManager):
    """执行EPUB翻译任务"""
    
    # 初始化组件
    epub_processor = EpubProcessor()
    translator = GLMTranslator(api_keys)
    translation_task = TranslationTask(translator)
    
    # 更新并发配置
    config.config_data.setdefault('concurrency', {})['max_concurrent'] = concurrent
    translator.semaphore = asyncio.Semaphore(concurrent)
    
    console.print("\\n📖 正在读取EPUB文件...")
    
    # 读取EPUB文件
    book = epub_processor.read_epub(str(input_file))
    text_items = epub_processor.extract_text_items(book)
    
    if not text_items:
        console.print("❌ 未找到可翻译的内容", style="red")
        return
    
    console.print(f"✅ 发现 {len(text_items)} 个章节")
    
    # 初始化进度跟踪器
    total_paragraphs = sum(len(item['paragraphs']) for item in text_items)
    progress_tracker = ProgressTracker(len(text_items))
    progress_tracker.total_paragraphs = total_paragraphs
    
    console.print(f"📝 总计 {total_paragraphs} 个段落待翻译\\n")
    
    # 翻译章节
    translated_items = []
    
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeRemainingColumn(),
        console=console,
        transient=True
    ) as progress:
        
        main_task = progress.add_task("总体进度", total=len(text_items))
        
        for i, item in enumerate(text_items):
            chapter_title = item['title']
            progress.update(main_task, description=f"翻译章节: {chapter_title[:30]}...")
            
            # 检查缓存
            cached_result = None
            if use_cache:
                cached_result = cache_manager.get_cached_chapter(item)
            
            if cached_result:
                console.print(f"📦 使用缓存: {chapter_title}")
                translated_items.append(cached_result)
            else:
                # 翻译章节
                console.print(f"🔄 翻译中: {chapter_title}")
                
                try:
                    result = await translation_task.process_chapter(item)
                    translated_items.append(result)
                    
                    # 保存到缓存
                    if use_cache:
                        cache_manager.save_chapter(result)
                    
                    # 显示成功信息
                    paragraph_count = len(result.get('translated_paragraphs', []))
                    console.print(f"✅ 完成: {chapter_title} ({paragraph_count} 段落)")
                    
                except Exception as e:
                    console.print(f"❌ 失败: {chapter_title} - {e}", style="red")
                    # 创建失败记录
                    failed_result = item.copy()
                    failed_result.update({
                        'translated_title': f"[翻译失败] {item['title']}",
                        'original_paragraphs': item['paragraphs'],
                        'translated_paragraphs': [f"[翻译失败] {p}" for p in item['paragraphs']],
                        'translation_completed': False
                    })
                    translated_items.append(failed_result)
            
            # 更新进度
            progress.update(main_task, advance=1)
    
    # 统计结果
    successful_chapters = len([item for item in translated_items if item.get('translation_completed', False)])
    console.print(f"\\n📊 翻译完成: {successful_chapters}/{len(text_items)} 个章节")
    
    if successful_chapters == 0:
        console.print("❌ 没有章节翻译成功", style="red")
        return
    
    # 生成双语EPUB
    console.print("\\n📚 正在生成双语EPUB文件...")
    
    try:
        epub_processor.create_bilingual_epub(book, translated_items, str(output))
        
        # 显示完成信息
        file_size = output.stat().st_size / (1024 * 1024)  # MB
        console.print(Panel(
            f"✅ 翻译完成！\\n\\n"
            f"📁 输出文件: {output}\\n"
            f"📊 文件大小: {file_size:.2f} MB\\n"
            f"📖 成功章节: {successful_chapters}/{len(text_items)}",
            title="🎉 任务完成",
            border_style="green"
        ))
        
    except Exception as e:
        console.print(f"❌ 生成EPUB文件失败: {e}", style="red")
        raise


if __name__ == '__main__':
    main()
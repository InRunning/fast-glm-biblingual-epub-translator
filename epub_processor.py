"""EPUB文件处理模块"""
import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup, NavigableString, Tag
from typing import List, Dict, Tuple, Generator
import re
import logging
from pathlib import Path


class EpubProcessor:
    """EPUB文件处理器"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def read_epub(self, epub_path: str) -> epub.EpubBook:
        """读取EPUB文件"""
        try:
            book = epub.read_epub(epub_path)
            self.logger.info(f"成功读取EPUB文件: {epub_path}")
            return book
        except Exception as e:
            self.logger.error(f"读取EPUB文件失败 {epub_path}: {e}")
            raise
    
    def extract_text_items(self, book: epub.EpubBook) -> List[Dict]:
        """提取EPUB中的文本内容"""
        text_items = []
        
        for item in book.get_items():
            # 只处理HTML文档
            if item.get_type() == ebooklib.ITEM_DOCUMENT:
                # 解析HTML内容
                soup = BeautifulSoup(item.get_body_content(), 'html.parser')
                
                # 提取章节标题
                title = self._extract_title(soup)
                
                # 提取段落文本
                paragraphs = self._extract_paragraphs(soup)
                
                if paragraphs:  # 只添加有内容的章节
                    text_items.append({
                        'item_id': item.get_id(),
                        'file_name': item.get_name(),
                        'title': title,
                        'paragraphs': paragraphs,
                        'original_content': str(soup),
                        'item_reference': item
                    })
                    
                    self.logger.debug(f"提取章节: {title}, 段落数: {len(paragraphs)}")
        
        self.logger.info(f"总共提取 {len(text_items)} 个章节")
        return text_items
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """提取章节标题"""
        # 查找标题标签
        title_tags = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        if title_tags:
            return title_tags[0].get_text(strip=True)
        
        # 查找title标签
        title_tag = soup.find('title')
        if title_tag:
            return title_tag.get_text(strip=True)
        
        return "未命名章节"
    
    def _extract_paragraphs(self, soup: BeautifulSoup) -> List[str]:
        """提取段落文本"""
        paragraphs = []
        
        # 移除脚本和样式标签
        for script in soup(["script", "style"]):
            script.decompose()
        
        # 提取段落
        for p in soup.find_all('p'):
            text = p.get_text(strip=True)
            if text and len(text) > 10:  # 过滤掉太短的段落
                paragraphs.append(text)
        
        # 如果没有找到段落，尝试提取其他文本元素
        if not paragraphs:
            for tag in soup.find_all(['div', 'span', 'section']):
                text = tag.get_text(strip=True)
                if text and len(text) > 20:
                    paragraphs.append(text)
        
        return paragraphs
    
    def create_bilingual_content(self, original_paragraphs: List[str], 
                               translated_paragraphs: List[str], 
                               title: str, translated_title: str) -> str:
        """创建中英对照内容"""
        html_content = f"""
        <html xmlns="http://www.w3.org/1999/xhtml">
        <head>
            <title>{translated_title}</title>
            <style type="text/css">
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    margin: 2em;
                }}
                .chapter-title {{
                    text-align: center;
                    margin-bottom: 2em;
                }}
                .original-title {{
                    color: #333;
                    font-size: 1.5em;
                    margin-bottom: 0.5em;
                }}
                .translated-title {{
                    color: #666;
                    font-size: 1.3em;
                    margin-bottom: 2em;
                }}
                .paragraph-pair {{
                    margin-bottom: 2em;
                    border-left: 3px solid #e0e0e0;
                    padding-left: 1em;
                }}
                .original-text {{
                    color: #333;
                    font-size: 1.1em;
                    margin-bottom: 0.8em;
                    line-height: 1.8;
                }}
                .translated-text {{
                    color: #555;
                    font-size: 1em;
                    font-style: italic;
                    line-height: 1.6;
                }}
            </style>
        </head>
        <body>
            <div class="chapter-title">
                <h1 class="original-title">{title}</h1>
                <h2 class="translated-title">{translated_title}</h2>
            </div>
        """
        
        # 添加段落对照
        for i, (orig, trans) in enumerate(zip(original_paragraphs, translated_paragraphs)):
            html_content += f"""
            <div class="paragraph-pair">
                <p class="original-text">{self._escape_html(orig)}</p>
                <p class="translated-text">{self._escape_html(trans)}</p>
            </div>
            """
        
        html_content += """
        </body>
        </html>
        """
        
        return html_content
    
    def _escape_html(self, text: str) -> str:
        """转义HTML特殊字符"""
        return (text.replace('&', '&amp;')
                   .replace('<', '&lt;')
                   .replace('>', '&gt;')
                   .replace('"', '&quot;')
                   .replace("'", '&#x27;'))
    
    def create_bilingual_epub(self, original_book: epub.EpubBook, 
                            translated_items: List[Dict], 
                            output_path: str):
        """创建双语EPUB文件"""
        # 创建新的EPUB书籍
        new_book = epub.EpubBook()
        
        # 复制元数据
        new_book.set_identifier(original_book.get_metadata('DC', 'identifier')[0][0] + '_bilingual')
        original_title = original_book.get_metadata('DC', 'title')[0][0]
        new_book.set_title(f"{original_title} (中英对照版)")
        new_book.set_language('zh-CN')
        
        # 复制作者信息
        authors = original_book.get_metadata('DC', 'creator')
        for author in authors:
            new_book.add_author(author[0])
        
        # 添加翻译说明
        new_book.add_author("AI翻译", role="translator")
        
        # 创建样式文件
        style_css = """
        body {
            font-family: Arial, sans-serif;
            line-height: 1.6;
            margin: 2em;
        }
        .chapter-title {
            text-align: center;
            margin-bottom: 2em;
        }
        .original-title {
            color: #333;
            font-size: 1.5em;
            margin-bottom: 0.5em;
        }
        .translated-title {
            color: #666;
            font-size: 1.3em;
            margin-bottom: 2em;
        }
        .paragraph-pair {
            margin-bottom: 2em;
            border-left: 3px solid #e0e0e0;
            padding-left: 1em;
        }
        .original-text {
            color: #333;
            font-size: 1.1em;
            margin-bottom: 0.8em;
            line-height: 1.8;
        }
        .translated-text {
            color: #555;
            font-size: 1em;
            font-style: italic;
            line-height: 1.6;
        }
        """
        
        nav_css = epub.EpubItem(
            uid="style_nav",
            file_name="style/nav.css",
            media_type="text/css",
            content=style_css
        )
        new_book.add_item(nav_css)
        
        # 添加章节
        chapters = []
        toc = []
        
        for i, item in enumerate(translated_items):
            # 创建双语HTML内容
            bilingual_html = self.create_bilingual_content(
                item['original_paragraphs'],
                item['translated_paragraphs'],
                item['title'],
                item['translated_title']
            )
            
            # 创建章节
            chapter = epub.EpubHtml(
                title=item['translated_title'],
                file_name=f"chapter_{i+1}.xhtml",
                lang="zh-CN"
            )
            chapter.content = bilingual_html
            
            # 添加样式引用
            chapter.add_item(nav_css)
            
            new_book.add_item(chapter)
            chapters.append(chapter)
            
            # 添加到目录
            toc.append(epub.Link(f"chapter_{i+1}.xhtml", item['translated_title'], f"ch{i+1}"))
        
        # 设置目录
        new_book.toc = toc
        
        # 添加导航文件
        new_book.add_item(epub.EpubNcx())
        new_book.add_item(epub.EpubNav())
        
        # 设置spine
        new_book.spine = ['nav'] + chapters
        
        # 写入文件
        epub.write_epub(output_path, new_book, {})
        self.logger.info(f"双语EPUB文件已创建: {output_path}")
        
        return output_path
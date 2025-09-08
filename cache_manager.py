"""翻译缓存管理模块"""
import json
import hashlib
import os
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime
from config import config


class CacheManager:
    """翻译缓存管理器"""
    
    def __init__(self, cache_dir: Optional[str] = None):
        self.cache_dir = Path(cache_dir or config.cache_dir)
        self.cache_dir.mkdir(exist_ok=True)
        self.logger = logging.getLogger(__name__)
        
        # 缓存索引文件
        self.index_file = self.cache_dir / "cache_index.json"
        self.load_index()
    
    def load_index(self):
        """加载缓存索引"""
        if self.index_file.exists():
            try:
                with open(self.index_file, 'r', encoding='utf-8') as f:
                    self.index = json.load(f)
            except Exception as e:
                self.logger.warning(f"加载缓存索引失败: {e}")
                self.index = {}
        else:
            self.index = {}
    
    def save_index(self):
        """保存缓存索引"""
        try:
            with open(self.index_file, 'w', encoding='utf-8') as f:
                json.dump(self.index, f, ensure_ascii=False, indent=2)
        except Exception as e:
            self.logger.error(f"保存缓存索引失败: {e}")
    
    def _generate_cache_key(self, text: str, context: str = "") -> str:
        """生成缓存键"""
        content = f"{text}|{context}"
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def _generate_chapter_key(self, chapter_data: Dict) -> str:
        """生成章节缓存键"""
        # 使用章节文件名和标题生成键
        content = f"{chapter_data.get('file_name', '')}|{chapter_data.get('title', '')}"
        # 添加段落内容的哈希
        paragraphs_hash = hashlib.sha256(
            ''.join(chapter_data.get('paragraphs', [])).encode()
        ).hexdigest()[:8]
        content += f"|{paragraphs_hash}"
        
        return hashlib.sha256(content.encode()).hexdigest()[:16]
    
    def get_cached_translation(self, text: str, context: str = "") -> Optional[str]:
        """获取缓存的翻译"""
        cache_key = self._generate_cache_key(text, context)
        cache_file = self.cache_dir / f"{cache_key}.json"
        
        if cache_file.exists():
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cache_data = json.load(f)
                
                # 检查缓存是否有效
                if self._is_cache_valid(cache_data):
                    self.logger.debug(f"缓存命中: {text[:50]}...")
                    return cache_data['translation']
                else:
                    self.logger.debug(f"缓存过期: {cache_key}")
                    cache_file.unlink()  # 删除过期缓存
                    
            except Exception as e:
                self.logger.warning(f"读取缓存失败: {e}")
        
        return None
    
    def save_translation(self, text: str, translation: str, context: str = ""):
        """保存翻译到缓存"""
        cache_key = self._generate_cache_key(text, context)
        cache_file = self.cache_dir / f"{cache_key}.json"
        
        cache_data = {
            'original': text,
            'translation': translation,
            'context': context,
            'timestamp': datetime.now().isoformat(),
            'cache_key': cache_key
        }
        
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(cache_data, f, ensure_ascii=False, indent=2)
            
            # 更新索引
            self.index[cache_key] = {
                'file': cache_file.name,
                'timestamp': cache_data['timestamp'],
                'original_length': len(text),
                'translation_length': len(translation)
            }
            self.save_index()
            
            self.logger.debug(f"缓存保存: {cache_key}")
            
        except Exception as e:
            self.logger.error(f"保存缓存失败: {e}")
    
    def get_cached_chapter(self, chapter_data: Dict) -> Optional[Dict]:
        """获取缓存的章节翻译"""
        chapter_key = self._generate_chapter_key(chapter_data)
        cache_file = self.cache_dir / f"chapter_{chapter_key}.json"
        
        if cache_file.exists():
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    cached_chapter = json.load(f)
                
                if self._is_cache_valid(cached_chapter):
                    self.logger.info(f"章节缓存命中: {chapter_data.get('title', 'Unknown')}")
                    return cached_chapter
                else:
                    self.logger.debug(f"章节缓存过期: {chapter_key}")
                    cache_file.unlink()
                    
            except Exception as e:
                self.logger.warning(f"读取章节缓存失败: {e}")
        
        return None
    
    def save_chapter(self, chapter_data: Dict):
        """保存章节翻译到缓存"""
        chapter_key = self._generate_chapter_key(chapter_data)
        cache_file = self.cache_dir / f"chapter_{chapter_key}.json"
        
        # 添加缓存元数据
        cached_chapter = chapter_data.copy()
        cached_chapter.update({
            'cache_key': chapter_key,
            'cache_timestamp': datetime.now().isoformat(),
            'cache_version': '1.0'
        })
        
        try:
            with open(cache_file, 'w', encoding='utf-8') as f:
                json.dump(cached_chapter, f, ensure_ascii=False, indent=2)
            
            # 更新索引
            self.index[f"chapter_{chapter_key}"] = {
                'type': 'chapter',
                'file': cache_file.name,
                'timestamp': cached_chapter['cache_timestamp'],
                'title': chapter_data.get('title', ''),
                'paragraph_count': len(chapter_data.get('paragraphs', []))
            }
            self.save_index()
            
            self.logger.debug(f"章节缓存保存: {chapter_data.get('title', '')}")
            
        except Exception as e:
            self.logger.error(f"保存章节缓存失败: {e}")
    
    def _is_cache_valid(self, cache_data: Dict, max_age_days: int = 30) -> bool:
        """检查缓存是否有效"""
        try:
            timestamp = datetime.fromisoformat(cache_data.get('cache_timestamp', cache_data.get('timestamp', '')))
            age_days = (datetime.now() - timestamp).days
            return age_days <= max_age_days
        except Exception:
            return False
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        stats = {
            'total_items': len(self.index),
            'chapter_count': 0,
            'translation_count': 0,
            'total_size_mb': 0,
            'cache_files': []
        }
        
        for key, info in self.index.items():
            if info.get('type') == 'chapter':
                stats['chapter_count'] += 1
            else:
                stats['translation_count'] += 1
            
            # 计算文件大小
            cache_file = self.cache_dir / info['file']
            if cache_file.exists():
                size_mb = cache_file.stat().st_size / (1024 * 1024)
                stats['total_size_mb'] += size_mb
                stats['cache_files'].append({
                    'file': info['file'],
                    'size_mb': round(size_mb, 3),
                    'timestamp': info['timestamp']
                })
        
        stats['total_size_mb'] = round(stats['total_size_mb'], 2)
        return stats
    
    def clear_cache(self, older_than_days: Optional[int] = None):
        """清理缓存"""
        cleared_count = 0
        
        for key, info in list(self.index.items()):
            should_remove = False
            
            if older_than_days:
                try:
                    timestamp = datetime.fromisoformat(info['timestamp'])
                    age_days = (datetime.now() - timestamp).days
                    should_remove = age_days > older_than_days
                except Exception:
                    should_remove = True  # 无效时间戳的缓存也清理
            else:
                should_remove = True  # 清理所有缓存
            
            if should_remove:
                cache_file = self.cache_dir / info['file']
                if cache_file.exists():
                    try:
                        cache_file.unlink()
                        del self.index[key]
                        cleared_count += 1
                    except Exception as e:
                        self.logger.warning(f"删除缓存文件失败: {e}")
        
        self.save_index()
        self.logger.info(f"清理了 {cleared_count} 个缓存文件")
        return cleared_count


class ProgressTracker:
    """翻译进度跟踪器"""
    
    def __init__(self, total_chapters: int):
        self.total_chapters = total_chapters
        self.completed_chapters = 0
        self.total_paragraphs = 0
        self.completed_paragraphs = 0
        self.start_time = datetime.now()
        self.logger = logging.getLogger(__name__)
    
    def update_chapter_progress(self, chapter_completed: bool = False, 
                              paragraphs_in_chapter: int = 0):
        """更新章节进度"""
        if chapter_completed:
            self.completed_chapters += 1
        
        if paragraphs_in_chapter > 0:
            self.total_paragraphs += paragraphs_in_chapter
    
    def update_paragraph_progress(self, paragraphs_completed: int):
        """更新段落进度"""
        self.completed_paragraphs += paragraphs_completed
    
    def get_progress_report(self) -> Dict[str, Any]:
        """获取进度报告"""
        elapsed_time = datetime.now() - self.start_time
        elapsed_seconds = elapsed_time.total_seconds()
        
        chapter_progress = self.completed_chapters / self.total_chapters if self.total_chapters > 0 else 0
        paragraph_progress = self.completed_paragraphs / self.total_paragraphs if self.total_paragraphs > 0 else 0
        
        # 估计剩余时间
        if chapter_progress > 0:
            estimated_total_time = elapsed_seconds / chapter_progress
            estimated_remaining = estimated_total_time - elapsed_seconds
        else:
            estimated_remaining = 0
        
        return {
            'chapter_progress': {
                'completed': self.completed_chapters,
                'total': self.total_chapters,
                'percentage': round(chapter_progress * 100, 1)
            },
            'paragraph_progress': {
                'completed': self.completed_paragraphs,
                'total': self.total_paragraphs,
                'percentage': round(paragraph_progress * 100, 1)
            },
            'time': {
                'elapsed_seconds': round(elapsed_seconds),
                'estimated_remaining_seconds': round(max(0, estimated_remaining)),
                'start_time': self.start_time.isoformat()
            }
        }
    
    def print_progress(self):
        """打印进度信息"""
        report = self.get_progress_report()
        
        print(f"\\r进度: 章节 {report['chapter_progress']['completed']}/{report['chapter_progress']['total']} "
              f"({report['chapter_progress']['percentage']}%) | "
              f"段落 {report['paragraph_progress']['completed']}/{report['paragraph_progress']['total']} "
              f"({report['paragraph_progress']['percentage']}%) | "
              f"用时 {report['time']['elapsed_seconds']}s", end="")
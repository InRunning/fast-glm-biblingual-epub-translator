"""GLM翻译模块"""
import asyncio
import aiohttp
import time
import logging
import random
from typing import List, Dict, Optional, Tuple
from zai import ZhipuAiClient
from config import config


class GLMTranslator:
    """GLM翻译器"""
    
    def __init__(self, api_keys: List[str]):
        self.api_keys = api_keys if api_keys else config.glm_api_keys
        self.clients = [ZhipuAiClient(api_key=key) for key in self.api_keys]
        self.current_client_index = 0
        self.logger = logging.getLogger(__name__)
        
        if not self.clients:
            raise ValueError("没有提供有效的GLM API密钥")
        
        self.logger.info(f"初始化GLM翻译器，共{len(self.clients)}个API密钥")
        
        # 翻译配置
        self.model = config.glm_model
        self.temperature = config.translation_config.get('temperature', 0.3)
        self.max_tokens = config.translation_config.get('max_tokens', 2000)
        self.max_retries = config.config_data.get('glm', {}).get('max_retries', 3)
        
        # 并发控制
        self.semaphore = asyncio.Semaphore(config.max_concurrent)
        self.request_delay = config.config_data.get('concurrency', {}).get('request_delay', 0.5)
    
    def get_next_client(self) -> ZhipuAiClient:
        """获取下一个可用的客户端（负载均衡）"""
        client = self.clients[self.current_client_index]
        self.current_client_index = (self.current_client_index + 1) % len(self.clients)
        return client
    
    async def translate_text(self, text: str, context: str = "") -> Optional[str]:
        """翻译单段文本"""
        async with self.semaphore:
            for attempt in range(self.max_retries):
                try:
                    client = self.get_next_client()
                    
                    # 构建翻译提示词
                    system_prompt = self._build_system_prompt()
                    user_prompt = self._build_user_prompt(text, context)
                    
                    # 使用asyncio.wait_for添加超时控制
                    response = await asyncio.wait_for(
                        asyncio.to_thread(
                            client.chat.completions.create,
                            model=self.model,
                            messages=[
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": user_prompt}
                            ],
                            temperature=self.temperature,
                            max_tokens=self.max_tokens
                        ),
                        timeout=60.0  # 60秒超时
                    )
                    
                    translation = response.choices[0].message.content.strip()
                    
                    # 清理翻译结果
                    translation = self._clean_translation(translation)
                    
                    # 添加请求延迟
                    await asyncio.sleep(self.request_delay)
                    
                    self.logger.debug(f"翻译成功: {text[:50]}... -> {translation[:50]}...")
                    return translation
                    
                except asyncio.TimeoutError:
                    self.logger.warning(f"翻译超时 (尝试 {attempt + 1}/{self.max_retries})")
                    if attempt < self.max_retries - 1:
                        wait_time = (2 ** attempt) + random.uniform(0, 1)
                        await asyncio.sleep(wait_time)
                except Exception as e:
                    self.logger.warning(f"翻译失败 (尝试 {attempt + 1}/{self.max_retries}): {e}")
                    if attempt < self.max_retries - 1:
                        # 指数退避
                        wait_time = (2 ** attempt) + random.uniform(0, 1)
                        await asyncio.sleep(wait_time)
                    else:
                        self.logger.error(f"翻译最终失败: {text[:100]}...")
                        return None
    
    def _build_system_prompt(self) -> str:
        """构建系统提示词"""
        return """你是一个专业的英文到中文翻译专家。请遵循以下要求：

1. 准确翻译英文文本为中文，保持原文的语义和语调
2. 使用流畅自然的中文表达，符合中文阅读习惯
3. 保持专业术语的准确性
4. 对于人名、地名等专有名词，使用通用的中文翻译
5. 只输出翻译结果，不要添加任何解释或注释
6. 保持原文的段落结构和格式

翻译风格：
- 文学作品：优美流畅，注重文学性
- 技术文档：准确专业，使用标准术语  
- 对话：自然口语化
- 叙述：简洁明了，逻辑清晰"""

    def _build_user_prompt(self, text: str, context: str = "") -> str:
        """构建用户提示词"""
        prompt = f"请将以下英文文本翻译为中文：\n\n{text}"
        
        if context:
            prompt = f"上下文：{context}\n\n" + prompt
        
        return prompt
    
    def _clean_translation(self, translation: str) -> str:
        """清理翻译结果"""
        # 移除可能的引号和多余空白
        translation = translation.strip().strip('"').strip("'")
        
        # 移除可能的前缀说明
        prefixes_to_remove = [
            "翻译：", "翻译结果：", "中文翻译：", 
            "Translation:", "译文：", "译："
        ]
        
        for prefix in prefixes_to_remove:
            if translation.startswith(prefix):
                translation = translation[len(prefix):].strip()
        
        return translation
    
    async def translate_paragraphs_batch(self, paragraphs: List[str], 
                                       chapter_title: str = "") -> List[str]:
        """批量翻译多个段落（一次API调用处理多个段落）"""
        if not paragraphs:
            return []
            
        # 构建批量翻译的提示词
        system_prompt = """你是一个专业的英文到中文翻译专家。请按照以下格式批量翻译多个英文段落：

要求：
1. 保持段落顺序，逐个翻译
2. 每个翻译结果单独一行，使用"译文X："作为前缀
3. 准确翻译，保持原文语义和语调
4. 使用流畅自然的中文表达
5. 不要添加任何解释或注释

输出格式：
译文1：[第一段的中文翻译]
译文2：[第二段的中文翻译]
译文3：[第三段的中文翻译]
..."""

        # 构建包含所有段落的用户提示
        context = f"章节：{chapter_title}\n\n" if chapter_title else ""
        paragraphs_text = ""
        for i, paragraph in enumerate(paragraphs, 1):
            paragraphs_text += f"段落{i}：{paragraph}\n\n"
        
        user_prompt = f"{context}请将以下英文段落逐个翻译为中文：\n\n{paragraphs_text.strip()}"
        
        try:
            async with self.semaphore:
                client = self.get_next_client()
                
                response = await asyncio.wait_for(
                    asyncio.to_thread(
                        client.chat.completions.create,
                        model=self.model,
                        messages=[
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": user_prompt}
                        ],
                        temperature=self.temperature,
                        max_tokens=min(self.max_tokens * len(paragraphs), 8000)  # 根据段落数量调整max_tokens
                    ),
                    timeout=120.0  # 批量翻译给更长时间
                )
                
                translation_text = response.choices[0].message.content.strip()
                
                # 解析批量翻译结果
                translations = self._parse_batch_translations(translation_text, paragraphs)
                
                self.logger.debug(f"批量翻译成功: {len(paragraphs)} 个段落")
                return translations
                
        except asyncio.TimeoutError:
            self.logger.error(f"批量翻译超时，回退到逐个翻译")
            return await self._fallback_individual_translation(paragraphs, chapter_title)
        except Exception as e:
            self.logger.error(f"批量翻译失败: {e}，回退到逐个翻译")
            return await self._fallback_individual_translation(paragraphs, chapter_title)
    
    def _parse_batch_translations(self, translation_text: str, original_paragraphs: List[str]) -> List[str]:
        """解析批量翻译的结果"""
        translations = []
        lines = translation_text.split('\n')
        
        # 尝试解析"译文X："格式
        translation_lines = []
        for line in lines:
            line = line.strip()
            if line.startswith('译文') and '：' in line:
                # 提取"译文X："后面的内容
                content = line.split('：', 1)[1].strip()
                if content:
                    translation_lines.append(content)
        
        # 如果解析的翻译数量与原文一致，使用解析结果
        if len(translation_lines) == len(original_paragraphs):
            return translation_lines
        
        # 否则尝试按行分割
        all_lines = [line.strip() for line in lines if line.strip()]
        if len(all_lines) == len(original_paragraphs):
            return all_lines
        
        # 如果都不匹配，返回错误标记
        self.logger.warning(f"批量翻译结果解析失败，期望{len(original_paragraphs)}个翻译，得到{len(translation_lines)}个")
        return [f"[解析失败] {p}" for p in original_paragraphs]
    
    async def _fallback_individual_translation(self, paragraphs: List[str], chapter_title: str) -> List[str]:
        """回退到逐个翻译的方法"""
        self.logger.info(f"回退到逐个翻译 {len(paragraphs)} 个段落")
        translations = []
        
        for i, paragraph in enumerate(paragraphs):
            context = f"章节：{chapter_title}" if chapter_title else ""
            try:
                result = await self.translate_text(paragraph, context)
                if result:
                    translations.append(result)
                else:
                    translations.append(f"[翻译失败] {paragraph}")
            except Exception as e:
                self.logger.error(f"段落 {i+1} 翻译失败: {e}")
                translations.append(f"[翻译失败] {paragraph}")
            
            # 个别翻译间的短暂延迟
            await asyncio.sleep(0.5)
        
        return translations

    async def translate_paragraphs(self, paragraphs: List[str], 
                                 chapter_title: str = "") -> List[str]:
        """智能批量翻译段落"""
        self.logger.info(f"开始翻译 {len(paragraphs)} 个段落")
        
        if not paragraphs:
            return []
        
        # 根据段落数量和长度决定翻译策略
        total_chars = sum(len(p) for p in paragraphs)
        
        # 如果段落较少且总字符数不太大，尝试批量翻译
        if len(paragraphs) <= 15 and total_chars <= 3000:
            self.logger.info("使用批量翻译模式")
            return await self.translate_paragraphs_batch(paragraphs, chapter_title)
        
        # 否则分批处理，每批尝试批量翻译
        self.logger.info("使用分批批量翻译模式")
        batch_size = min(8, len(paragraphs))  # 每批最多8个段落
        translations = []
        failed_count = 0
        
        for i in range(0, len(paragraphs), batch_size):
            batch = paragraphs[i:i+batch_size]
            batch_start = i + 1
            batch_end = min(i + batch_size, len(paragraphs))
            
            self.logger.info(f"批量翻译第 {batch_start}-{batch_end} 段落")
            
            try:
                batch_translations = await self.translate_paragraphs_batch(batch, chapter_title)
                
                # 检查批量翻译结果
                success_count = len([t for t in batch_translations if not t.startswith('[翻译失败]') and not t.startswith('[解析失败]')])
                translations.extend(batch_translations)
                failed_count += len(batch) - success_count
                
                self.logger.info(f"批次完成: 成功 {success_count}/{len(batch)}")
                
                # 批次间延迟
                if i + batch_size < len(paragraphs):
                    await asyncio.sleep(3.0)
                    
            except Exception as e:
                self.logger.error(f"批次 {batch_start}-{batch_end} 处理失败: {e}")
                # 整个批次失败，标记为失败
                translations.extend([f"[翻译失败] {p}" for p in batch])
                failed_count += len(batch)
        
        self.logger.info(f"翻译完成: 成功 {len(paragraphs) - failed_count}/{len(paragraphs)}")
        
        return translations
    
    async def translate_title(self, title: str) -> str:
        """翻译标题"""
        self.logger.debug(f"翻译标题: {title}")
        
        # 使用特殊的标题翻译提示
        system_prompt = """你是专业的英文到中文翻译专家。请将英文标题翻译为简洁、准确的中文标题。

要求：
1. 只输出翻译后的标题，不要任何解释
2. 保持标题的简洁性和可读性
3. 使用符合中文习惯的标题格式
4. 对于书籍章节标题，使用文学性的表达"""
        
        user_prompt = f"请将以下英文标题翻译为中文：\n\n{title}"
        
        try:
            client = self.get_next_client()
            
            response = await asyncio.wait_for(
                asyncio.to_thread(
                    client.chat.completions.create,
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=0.1,  # 标题翻译使用更低的温度
                    max_tokens=100
                ),
                timeout=30.0  # 30秒超时
            )
            
            translation = response.choices[0].message.content.strip()
            translation = self._clean_translation(translation)
            
            self.logger.debug(f"标题翻译结果: {title} -> {translation}")
            return translation
            
        except asyncio.TimeoutError:
            self.logger.error(f"标题翻译超时: {title}")
            return f"[翻译超时] {title}"
        except Exception as e:
            self.logger.error(f"标题翻译失败: {e}")
            return f"[翻译失败] {title}"


class TranslationTask:
    """翻译任务管理器"""
    
    def __init__(self, translator: GLMTranslator):
        self.translator = translator
        self.logger = logging.getLogger(__name__)
    
    async def process_chapter(self, chapter_data: Dict) -> Dict:
        """处理单个章节的翻译"""
        chapter_title = chapter_data['title']
        paragraphs = chapter_data['paragraphs']
        
        self.logger.info(f"处理章节: {chapter_title}")
        
        # 翻译标题
        translated_title = await self.translator.translate_title(chapter_title)
        
        # 翻译段落
        translated_paragraphs = await self.translator.translate_paragraphs(
            paragraphs, chapter_title
        )
        
        # 返回翻译结果
        result = chapter_data.copy()
        result.update({
            'translated_title': translated_title,
            'original_paragraphs': paragraphs,
            'translated_paragraphs': translated_paragraphs,
            'translation_completed': True
        })
        
        return result
    
    async def process_chapters(self, chapters_data: List[Dict]) -> List[Dict]:
        """处理多个章节的翻译"""
        self.logger.info(f"开始处理 {len(chapters_data)} 个章节")
        
        results = []
        for i, chapter_data in enumerate(chapters_data, 1):
            self.logger.info(f"处理进度: {i}/{len(chapters_data)}")
            
            try:
                result = await self.process_chapter(chapter_data)
                results.append(result)
                
                # 简单的进度报告
                success_rate = len([r for r in results if r.get('translation_completed')]) / len(results)
                self.logger.info(f"章节 {i} 完成，当前成功率: {success_rate:.1%}")
                
            except Exception as e:
                self.logger.error(f"章节 {i} 处理失败: {e}")
                # 添加失败的记录
                failed_result = chapter_data.copy()
                failed_result.update({
                    'translated_title': f"[翻译失败] {chapter_data['title']}",
                    'original_paragraphs': chapter_data['paragraphs'],
                    'translated_paragraphs': [f"[翻译失败] {p}" for p in chapter_data['paragraphs']],
                    'translation_completed': False,
                    'error': str(e)
                })
                results.append(failed_result)
        
        completed_count = len([r for r in results if r.get('translation_completed')])
        self.logger.info(f"翻译完成: {completed_count}/{len(results)} 个章节成功")
        
        return results
# epub双语翻译工具需求规格

## 基本功能
实现一个epub双语翻译工具，将英文epub书籍翻译成中英对照版本，使用Python开发。

## 技术栈要求
- Python 3.8+ + venv虚拟环境
- 使用ebooklib库处理epub文件（参考docs/ebooklib.md）
- 使用GLM大模型进行翻译（参考docs/glm服务调用.md）

## 功能规格
1. **输入输出**：支持EPUB2/3格式，输出中英对照版本（原文在上，译文在下）
2. **并发翻译**：支持多API key负载均衡，可配置并发数（默认3）
3. **缓存机制**：翻译结果缓存到.cache目录，支持断点续传
4. **进度显示**：实时显示翻译进度和统计信息
5. **错误处理**：API失败重试（最多3次），网络异常处理
6. **配置管理**：支持配置文件和环境变量配置

## 命令行接口设计
```bash
python epub_translator.py input.epub -o output.epub --keys key1,key2,key3 --concurrent 3
```

## 质量要求
- 保持原有epub格式和样式
- 处理章节标题翻译
- 跳过图片和表格内容
- 提供翻译质量检查机制
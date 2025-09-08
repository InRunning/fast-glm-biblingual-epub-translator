# 修复程序卡住问题

## 🔍 问题分析

从您的日志看，程序在处理49个段落的并发翻译时卡住了。主要问题：

1. **过多并发任务**：49个翻译任务同时运行可能导致资源竞争
2. **API调用阻塞**：GLM客户端可能在某个请求上卡住
3. **缺少超时控制**：没有对单个请求设置超时

## ✅ 已实施的修复

### 1. 添加超时控制
```python
response = await asyncio.wait_for(
    asyncio.to_thread(
        client.chat.completions.create,
        # ... 参数
    ),
    timeout=60.0  # 60秒超时
)
```

### 2. 分批处理段落
- 将49个段落分成多个批次（每批最多10个）
- 批次间添加延迟，避免API限流
- 每批次设置5分钟超时

### 3. 异步化同步调用
- 使用 `asyncio.to_thread()` 将同步的GLM API调用转换为异步
- 避免阻塞事件循环

## 🧪 测试修复

运行测试脚本验证翻译功能：

```bash
source venv/bin/activate
python test_translation.py
```

## 🚀 重新运行翻译

现在可以重新运行EPUB翻译：

```bash
source venv/bin/activate
python epub_translator.py books/ebooklib.epub -o books/ebooklib_bilingual.epub --concurrent 2 -v
```

## 📊 监控改进

修复后的程序会：
- 显示批次处理进度
- 记录超时和失败的段落
- 更好的错误处理和恢复
- 自动重试失败的请求

## 🛠️ 其他建议

1. **降低并发数**：从2改为1，更加稳定
2. **检查网络代理**：日志显示使用了代理127.0.0.1:7897，确保代理稳定
3. **监控API配额**：确保GLM API有足够余额和请求配额
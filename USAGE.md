# 使用说明

## VSCode调试配置

项目已配置好VSCode调试环境，包含以下调试配置：

### 1. EPUB翻译 - 翻译测试书籍
- 使用 `books/ebooklib.epub` 作为测试输入文件
- 输出到 `books/ebooklib_bilingual.epub`
- 并发数设置为2，启用详细日志

### 2. EPUB翻译 - 显示帮助
- 显示工具的完整帮助信息

### 3. EPUB翻译 - 显示缓存统计
- 查看当前缓存状态和统计信息

### 4. EPUB翻译 - 清理缓存
- 清理所有翻译缓存

### 5. 运行示例脚本
- 运行 `example.py` 示例代码

## 环境配置

### 1. 设置API密钥

复制 `env_template.txt` 为 `.env` 文件：
```bash
cp env_template.txt .env
```

然后编辑 `.env` 文件，填入您的GLM API密钥：
```
GLM_API_KEYS=your_real_api_key_1,your_real_api_key_2
```

### 2. 激活虚拟环境
```bash
source venv/bin/activate
```

## 使用方法

### 基本翻译
```bash
python epub_translator.py input.epub -o output_bilingual.epub
```

### 使用多个API密钥并发翻译
```bash
python epub_translator.py input.epub --keys key1,key2,key3 --concurrent 5 -o output.epub
```

### 查看缓存状态
```bash
python epub_translator.py --cache-stats
```

### 清理缓存
```bash
python epub_translator.py --clear-cache
```

## 调试技巧

1. **在VSCode中调试**：
   - 打开 Run and Debug 面板 (Ctrl+Shift+D)
   - 选择相应的调试配置
   - 点击运行按钮或按F5

2. **设置断点**：
   - 在代码行号左侧点击设置断点
   - 程序运行到断点时会暂停

3. **查看变量**：
   - 在调试时可以在Variables面板查看变量值
   - 使用Debug Console执行Python表达式

4. **日志调试**：
   - 使用 `-v` 或 `--verbose` 参数启用详细日志
   - 日志会显示详细的处理过程和错误信息

## 故障排除

1. **找不到模块错误**：
   - 确保激活了虚拟环境：`source venv/bin/activate`
   - 重新安装依赖：`pip install -r requirements.txt`

2. **API密钥问题**：
   - 检查 `.env` 文件是否正确配置
   - 确认API密钥有效且有足够余额

3. **VSCode调试问题**：
   - 检查Python解释器是否指向虚拟环境
   - 重新加载VSCode窗口：Ctrl+Shift+P -> "Developer: Reload Window"
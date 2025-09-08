# EPUB双语翻译工具

一个基于智谱GLM大模型的EPUB双语翻译工具，可以将英文EPUB书籍翻译成中英对照版本。

## ✨ 特性

- 🚀 **高效翻译**: 支持多API密钥并发翻译，提高翻译速度
- 📚 **格式保持**: 完美保持原EPUB的格式和样式
- 💾 **智能缓存**: 自动缓存翻译结果，支持断点续传
- 🎯 **中英对照**: 生成美观的中英对照版本，原文在上，译文在下
- 📊 **进度显示**: 实时显示翻译进度和统计信息
- 🔧 **灵活配置**: 支持配置文件和环境变量配置

## 📋 要求

- Python 3.8+
- 智谱AI GLM API密钥

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone <repository-url>
cd fast-glm-biblingual-epub-translator
```

### 2. 自动安装

```bash
chmod +x setup.sh
./setup.sh
```

### 3. 手动安装

```bash
# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 创建缓存目录
mkdir -p .cache
```

### 4. 配置API密钥

方法一：环境变量
```bash
export GLM_API_KEYS='your_key1,your_key2,your_key3'
```

方法二：配置文件
编辑 `config.yaml`:
```yaml
glm:
  api_keys:
    - your_key1
    - your_key2
    - your_key3
```

## 📖 使用方法

### 配置API密钥

首先复制环境变量模板：
```bash
cp env_template.txt .env
```

编辑`.env`文件，填入您的GLM API密钥：
```
GLM_API_KEYS=your_real_api_key_1,your_real_api_key_2
```

### 基本用法

```bash
# 激活虚拟环境
source venv/bin/activate

# 翻译EPUB文件
python epub_translator.py input.epub -o output_bilingual.epub
```

### VSCode调试

项目已配置好VSCode调试环境：

1. **在VSCode中打开项目**
2. **按F5或打开Run and Debug面板**
3. **选择以下任一调试配置**：
   - `EPUB翻译 - 翻译测试书籍` - 翻译测试EPUB文件
   - `EPUB翻译 - 显示帮助` - 显示帮助信息
   - `EPUB翻译 - 显示缓存统计` - 查看缓存状态  
   - `EPUB翻译 - 清理缓存` - 清理缓存
   - `运行示例脚本` - 运行示例代码

详细调试说明请参考 [USAGE.md](USAGE.md)。

### 高级选项

```bash
# 指定API密钥和并发数
python epub_translator.py book.epub \\
    --keys key1,key2,key3 \\
    --concurrent 5 \\
    -o book_bilingual.epub

# 查看缓存统计
python epub_translator.py --cache-stats

# 清理缓存
python epub_translator.py --clear-cache

# 详细日志输出
python epub_translator.py book.epub -v
```

### 完整参数说明

```
选项:
  -o, --output PATH       输出文件路径 (默认: input_bilingual.epub)
  --keys TEXT            GLM API密钥，用逗号分隔
  --concurrent INTEGER   并发数量 (默认: 3)
  --no-cache             禁用缓存
  --clear-cache          清理缓存并退出
  --cache-stats          显示缓存统计并退出
  -v, --verbose          详细日志输出
  --config-file PATH     配置文件路径
  --help                 显示此消息并退出
```

## ⚙️ 配置说明

`config.yaml` 完整配置示例：

```yaml
# GLM API 配置
glm:
  api_keys: []
  base_url: "https://open.bigmodel.cn/api/paas/v4/"
  model: "glm-4.5"
  max_retries: 3
  timeout: 30.0

# 并发配置
concurrency:
  max_concurrent: 3
  request_delay: 0.5

# 翻译配置
translation:
  source_language: "English"
  target_language: "Chinese"
  temperature: 0.3
  max_tokens: 2000

# 缓存配置
cache:
  directory: ".cache"
  enabled: true

# 日志配置
logging:
  level: "INFO"
  file: "translator.log"
```

## 📁 项目结构

```
├── epub_translator.py      # 主程序
├── config.py              # 配置管理
├── epub_processor.py       # EPUB处理
├── translator.py           # GLM翻译
├── cache_manager.py        # 缓存管理
├── requirements.txt        # 依赖文件
├── config.yaml            # 配置文件
├── setup.sh               # 安装脚本
└── README.md              # 说明文档
```

## 🎨 翻译效果

翻译后的EPUB文件将包含：
- 中英对照的章节内容
- 美观的排版样式
- 保持原有的章节结构
- 翻译后的章节标题

每个段落的显示格式：
```
[英文原文]
[中文译文]
```

## 💾 缓存机制

- 自动缓存所有翻译结果到 `.cache` 目录
- 支持断点续传，中断后重启会从缓存恢复
- 可以查看缓存统计和手动清理缓存
- 缓存文件按内容哈希命名，避免重复翻译

## 🔍 故障排除

### 常见问题

1. **API密钥问题**
   ```
   ❌ 请提供GLM API密钥
   ```
   解决：设置环境变量或配置文件中的API密钥

2. **网络连接问题**
   ```
   翻译失败 (尝试 1/3): Connection error
   ```
   解决：检查网络连接，工具会自动重试

3. **文件权限问题**
   ```
   PermissionError: [Errno 13] Permission denied
   ```
   解决：确保对输出目录有写权限

### 日志查看

启用详细日志查看详细错误信息：
```bash
python epub_translator.py book.epub -v
```

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📄 许可证

MIT License

## 🙏 致谢

- [ebooklib](https://github.com/aerkalov/ebooklib) - EPUB处理库
- [智谱AI](https://bigmodel.cn/) - GLM大模型服务
- [Rich](https://github.com/Textualize/rich) - 美观的命令行界面

---

如果这个工具对您有帮助，请给个⭐️星标支持！
# 开发指南

## 🚀 VSCode调试配置

项目已完整配置VSCode开发环境，包括调试配置和Pylance类型检查。

### Launch.json 配置

位置：`.vscode/launch.json`

包含以下调试配置：

1. **EPUB翻译 - 翻译测试书籍**
   - 使用测试文件 `books/ebooklib.epub`
   - 输出到 `books/ebooklib_bilingual.epub`
   - 并发数设为2，启用详细日志

2. **EPUB翻译 - 显示帮助**
   - 显示完整帮助信息

3. **EPUB翻译 - 显示缓存统计**
   - 查看当前缓存状态

4. **EPUB翻译 - 清理缓存**
   - 清理所有翻译缓存

5. **运行示例脚本**
   - 执行 `example.py` 示例代码

### VSCode设置

位置：`.vscode/settings.json`

关键配置：
- Python解释器路径：`./venv/bin/python`
- 额外Python路径包含site-packages
- 启用自动导入和类型检查
- 配置代码格式化

## 🔧 环境配置

### 1. 虚拟环境

```bash
# 激活虚拟环境
source venv/bin/activate

# 检查Python版本
python --version

# 检查包安装
python -c "import ebooklib, zai, rich, click; print('所有包正常')"
```

### 2. API密钥配置

复制环境变量模板：
```bash
cp env_template.txt .env
```

编辑 `.env` 文件：
```bash
GLM_API_KEYS=your_actual_api_key_1,your_actual_api_key_2
```

### 3. 项目结构

```
├── .vscode/
│   ├── launch.json          # 调试配置
│   └── settings.json        # VSCode设置
├── epub_translator.py       # 主程序
├── config.py               # 配置管理
├── epub_processor.py        # EPUB处理
├── translator.py           # GLM翻译
├── cache_manager.py        # 缓存管理
├── example.py              # 示例代码
├── requirements.txt        # 依赖包
├── config.yaml            # 默认配置
├── env_template.txt        # 环境变量模板
└── books/
    └── ebooklib.epub       # 测试文件
```

## 🐛 调试技巧

### 1. 在VSCode中调试

1. 打开项目文件夹
2. 按 `F5` 或打开 Run and Debug 面板
3. 选择相应的调试配置
4. 设置断点（点击行号左侧）
5. 开始调试

### 2. 断点调试

- **条件断点**：右键断点 > Edit Breakpoint
- **日志断点**：输出变量值而不停止执行
- **异常断点**：在异常处自动暂停

### 3. 调试面板

- **Variables**：查看当前作用域的变量
- **Watch**：监控特定表达式
- **Call Stack**：查看函数调用栈
- **Debug Console**：执行Python表达式

## 🔍 故障排除

### Pylance找不到模块

如果Pylance报告找不到模块：

1. 检查 `.vscode/settings.json` 中的路径配置
2. 重启VSCode：`Ctrl+Shift+P` > "Developer: Reload Window"
3. 检查Python解释器：`Ctrl+Shift+P` > "Python: Select Interpreter"

### 虚拟环境问题

```bash
# 重新创建虚拟环境
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 调试配置问题

1. 确保 `launch.json` 格式正确
2. 检查文件路径是否存在
3. 验证Python解释器路径

## 📝 代码规范

### 类型注解

```python
from typing import Optional, List, Dict, Any

def process_text(text: str, options: Optional[Dict[str, Any]] = None) -> List[str]:
    pass
```

### 错误处理

```python
try:
    result = risky_operation()
except SpecificError as e:
    logger.error(f"操作失败: {e}")
    return None
```

### 日志记录

```python
import logging

logger = logging.getLogger(__name__)

def my_function():
    logger.info("开始处理")
    logger.debug(f"详细信息: {details}")
    logger.error(f"错误: {error}")
```

## 🧪 测试

### 单元测试

```bash
# 测试基本功能
source venv/bin/activate
python epub_translator.py --help
python epub_translator.py --cache-stats
```

### 集成测试

```bash
# 使用示例文件测试翻译（需要API密钥）
python epub_translator.py books/ebooklib.epub -o test_output.epub --concurrent 1 -v
```

## 📚 参考资料

- [VSCode Python调试](https://code.visualstudio.com/docs/python/debugging)
- [Pylance设置](https://github.com/microsoft/pylance-release)
- [Click框架](https://click.palletsprojects.com/)
- [Rich库](https://rich.readthedocs.io/)
- [智谱AI文档](https://bigmodel.cn/)
# CSV 编辑器

一个简单的 CSV 文件编辑器，支持 Excel 风格的填充柄功能。

## 功能特点

- **CSV 文件操作**：打开、编辑、保存 CSV 文件
- **Excel 风格填充柄**：拖动填充柄复制或生成序列
- **智能序列生成**：
  - 数字序列：1, 2, 3... 或 10, 20, 30...
  - 日期序列：2024-01-01, 2024-01-02...
  - 月份名称：一月, 二月... 或 January, February...
  - 星期名称：星期一, 星期二... 或 Monday, Tuesday...
- **填充选项**：自动填充、复制、序列

## 安装

```bash
pip install -r requirements.txt
```

## 运行

```bash
cd E:/Projects/csv-editor
python src/main.py
```

或指定要打开的文件：

```bash
python src/main.py path/to/file.csv
```

## 使用填充柄

1. 选中一个或多个单元格
2. 将鼠标移到选区右下角的小方块
3. 按住鼠标左键拖动到目标位置
4. 释放鼠标完成填充

### 填充类型

- **自动填充**：根据内容自动判断是复制还是生成序列
- **复制**：复制源单元格内容
- **序列**：生成连续序列

## 运行测试

```bash
cd E:/Projects/csv-editor
pytest tests/ -v
```

## 项目结构

```
csv-editor/
├── src/
│   ├── main.py              # 主程序入口
│   ├── main_window.py       # 主窗口
│   ├── table_widget.py      # 带填充柄的表格控件
│   ├── fill_handle.py       # 填充柄逻辑
│   ├── csv_handler.py       # CSV读写
│   └── sequence_generator.py # 序列生成器
├── tests/
│   ├── test_sequence_generator.py
│   ├── test_csv_handler.py
│   └── test_fill_handle.py
├── requirements.txt
└── README.md
```

## 技术栈

- Python 3.x
- PyQt5
- pytest + pytest-qt

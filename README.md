# PPT2SVG

![PPT2SVG](resources/logo.png)

一个开箱即用的 Windows 桌面工具，将 PowerPoint（`.ppt` / `.pptx`）或 PDF 自动转换为 SVG，并自动裁剪留白。

An open-box Windows desktop tool that converts PowerPoint (`.ppt` / `.pptx`) or PDF files into SVG, with automatic whitespace cropping.


## 功能特性 / Features

- 支持 PPT 与 PDF 作为输入，自动按文件类型分流处理
- 每页幻灯片 / 每页 PDF 自动转换为独立 SVG
- 自动裁剪 SVG 留白（可设安全边距 `crop_margin`）
- 多线程转换 + 进度条
- 设置对话框（`crop_margin`、`output_folder_name`、`svg_name` 等）


- Accepts both PPT and PDF as input, with automatic handling based on file type
- Each slide / PDF page is converted into an individual SVG
- Automatic SVG whitespace cropping (configurable safe margin `crop_margin`)
- Multi-threaded conversion with a progress bar
- Settings dialog (`crop_margin`, `output_folder_name`, `svg_name`, etc.)


## 环境要求 / Requirements

- **仅支持 Windows**
- 本机已安装 **Microsoft PowerPoint**（转换链路通过 PowerPoint COM 驱动——这是已知的平台限制，而非待替换的缺陷）
- 从源码运行另需 Python 3.12

- **Windows only**
- **Microsoft PowerPoint** installed locally (the conversion pipeline is driven by PowerPoint COM — a known platform limitation, not a defect to be replaced)
- Running from source also requires Python 3.12

## 使用方式 / Usage

### 方式一：直接运行 exe（推荐） / Option 1: Run the exe (recommended)

从 Release 下载打包好的 zip 压缩包，解压后双击 P2S.exe 运行。

Download the packaged zip file from the Release page, extract it, and double-click P2S.exe to run.

### 方式二：从源码运行 / Option 2: Run from source

```bash
pip install -r requirements.txt
python main.py
```

## 工作原理 / How It Works

```
PPT ──(PowerPoint COM 另存 PDF)──▶ 临时 PDF ──(PyMuPDF 逐页提取)──▶ SVG
PDF ───────────────────────────────────────▶ PDF ──(PyMuPDF 逐页提取)──▶ SVG
                                                              │
                                                     （可选）裁剪留白
```

- PPT 经本机 PowerPoint 另存为临时 PDF；PDF 输入则跳过此步。
- PyMuPDF 将每一页渲染为 SVG。**文字以矢量路径形式保留**，因此在任何查看器中渲染保真、不依赖字体；代价是文字不可选中 / 搜索（输出不含 `<text>` 元素）。
- 裁剪由独立的 `core/cropper.py` 完成：渲染页面、检测非空白边界，再按安全边距生成裁剪框。

- A PPT is saved to a temporary PDF by the local PowerPoint; PDF input skips this step.
- PyMuPDF renders each page into SVG. **Text is preserved as vector paths**, so rendering is faithful in any viewer and does not depend on fonts — at the cost of text being non-selectable / non-searchable (the output contains no `<text>` elements).
- Cropping is handled by the standalone `core/cropper.py`: it renders the page, detects the non-blank bounding box, then applies the safe margin to produce the crop rectangle.

## 从源码打包（可选）/ Build from Source (optional)

```bash
pip install -r requirements.txt
pyinstaller main.spec
```

产物为单目录（`dist/P2S/`），生成的可执行文件名为 `P2S.exe`；应用图标与界面资源（`.ui` / `logo.png` / 默认配置）已随包携带。

The output is a single directory (`dist/P2S/`). The generated executable is named `P2S.exe`. The application icon and UI resources (`.ui` / `logo.png` / default config) are bundled automatically.

## 许可证 / License

本项目以 **AGPL-3.0** 发布。原因：核心依赖 PyMuPDF 采用 AGPL-3.0，为避免分发时许可证冲突，整体采用与之兼容的 AGPL-3.0。

This project is released under **AGPL-3.0**. Reason: the core dependency PyMuPDF is licensed under AGPL-3.0; to avoid license conflicts upon distribution, the whole project adopts the compatible AGPL-3.0.

## AI 辅助声明 / AI Assistance Disclosure

本项目由作者设计、开发并维护；整体代码与项目文档在 AI 编程助手的辅助下完成。

This project was designed, developed, and maintained by the author. The overall code and project documentation were completed with the assistance of an AI programming assistant. 

## 目录结构 / Project Structure

```
PPT2SVG/
├── main.py                  # 入口：创建 QApplication 与 MainWindow
├── main.spec                # PyInstaller 打包配置（单目录 + 图标）
├── requirements.txt         # 固定版本依赖
├── gui/
│   ├── main_window.py       # 主窗口：GUI 编排（不含转换逻辑）
│   ├── settings_dialog.py   # 设置对话框
│   ├── convert_worker.py    # 多线程转换（QThread）
│   └── ui/                  # Qt Designer 设计的 .ui 文件
├── core/
│   ├── converter.py         # PPT/PDF → SVG（纯逻辑，无 Qt 依赖）
│   └── cropper.py           # SVG 留白裁剪（纯逻辑）
├── config/
│   ├── settings.py          # 配置单例（唯一 json 访问层）
│   └── default_settings.json
├── resources/
│   └── logo.png             # 应用图标
└── docs/                    # 项目上下文文档
```
## Author

Chenye Zhu

GitHub: @Noxwii

Email: noxwii2026@gmail.com

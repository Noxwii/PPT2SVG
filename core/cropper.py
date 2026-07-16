import fitz  # PyMuPDF
from PIL import Image

# 留白检测参数（纯几何逻辑，不依赖 config；阈值/缩放固定）。
WHITESPACE_THRESHOLD = 240
RENDER_ZOOM = 4.0


def detect_content_rect(page, margin_pt: float = 0.0):
    """渲染页面、检测非空白内容边界，返回带安全边距的裁剪框。

    margin_pt 为四周额外留白（点）。整页为空白时返回 None，
    调用方应退化为整页导出。

    get_pixmap 按页面 /Rotate 渲染，旋转页的 pixmap 与 CropBox 所处的
    MediaBox 坐标系不一致，直接 set_cropbox 会触发 "CropBox not in
    MediaBox"。故渲染前临时归零旋转、检测后再恢复，使裁剪框落在
    MediaBox 坐标系；恢复旋转后 get_svg_image 仍按原方向输出。
    """

    saved_rot = page.rotation
    if saved_rot != 0:
        page.set_rotation(0)

    try:
        matrix = fitz.Matrix(RENDER_ZOOM, RENDER_ZOOM)
        pix = page.get_pixmap(matrix=matrix, alpha=False)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

        gray = img.convert("L")
        mask = gray.point(lambda p: 0 if p > WHITESPACE_THRESHOLD else 255)
        bbox = mask.getbbox()

        if bbox is None:
            return None

        x0, y0, x1, y1 = (coord / RENDER_ZOOM for coord in bbox)

        return fitz.Rect(
            max(0, x0 - margin_pt),
            max(0, y0 - margin_pt),
            min(page.rect.width, x1 + margin_pt),
            min(page.rect.height, y1 + margin_pt),
        )
    finally:
        if saved_rot != 0:
            page.set_rotation(saved_rot)


def crop_svg(page, margin_pt: float = 0.0) -> str:
    """返回逐页裁剪留白后的 SVG 文本；整页空白则整页导出。"""

    rect = detect_content_rect(page, margin_pt)

    if rect is not None:
        page.set_cropbox(rect)

    return page.get_svg_image()

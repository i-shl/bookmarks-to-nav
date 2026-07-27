"""
create_icons.py - 使用 Python 标准库生成 Chrome 扩展图标
无需任何第三方依赖，直接生成 PNG 文件

设计：
  - 圆角矩形背景（陶土色 #c2593f，与项目主色一致）
  - 中间白色书签图形（带 V 型底部缺口）

输出：
  extension/icons/icon16.png
  extension/icons/icon32.png
  extension/icons/icon48.png
  extension/icons/icon128.png
"""
import os
import struct
import zlib
import math

BG_COLOR = (194, 89, 63, 255)    # #c2593f 陶土色
FG_COLOR = (255, 255, 255, 255)  # 白色书签

def _chunk(chunk_type, data):
    """构造 PNG chunk: length + type + data + crc32"""
    c = chunk_type + data
    crc = zlib.crc32(c) & 0xffffffff
    return struct.pack('>I', len(data)) + c + struct.pack('>I', crc)

def make_png(width, height, pixels):
    """
    pixels: 二维 list，pixels[y][x] = (r, g, b, a)
    返回 PNG 文件字节
    """
    # PNG 文件签名
    sig = b'\x89PNG\r\n\x1a\n'
    # IHDR: width, height, bit_depth=8, color_type=6(RGBA), compression=0, filter=0, interlace=0
    ihdr_data = struct.pack('>IIBBBBB', width, height, 8, 6, 0, 0, 0)
    # 图像数据：每行前加 filter byte (0=None)
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        for x in range(width):
            r, g, b, a = pixels[y][x]
            raw.extend([r, g, b, a])
    idat_data = zlib.compress(bytes(raw), 9)
    return sig + _chunk(b'IHDR', ihdr_data) + _chunk(b'IDAT', idat_data) + _chunk(b'IEND', b'')

def in_rounded_rect(x, y, x0, y0, x1, y1, radius):
    """判断点 (x,y) 是否在圆角矩形内"""
    if x < x0 or x > x1 or y < y0 or y > y1:
        return False
    # 检查四个角
    corners = [
        (x0 + radius, y0 + radius),
        (x1 - radius, y0 + radius),
        (x0 + radius, y1 - radius),
        (x1 - radius, y1 - radius),
    ]
    for cx, cy in corners:
        # 判断是否在该角的影响区
        in_x_corner = (cx == x0 + radius and x < x0 + radius) or (cx == x1 - radius and x > x1 - radius)
        in_y_corner = (cy == y0 + radius and y < y0 + radius) or (cy == y1 - radius and y > y1 - radius)
        if in_x_corner and in_y_corner:
            dx = x - cx
            dy = y - cy
            if dx * dx + dy * dy > radius * radius:
                return False
    return True

def point_in_polygon(px, py, poly):
    """射线法判断点是否在多边形内"""
    n = len(poly)
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside

def draw_icon(size):
    """绘制指定尺寸的书签图标"""
    # 初始化全透明
    pixels = [[(0, 0, 0, 0)] * size for _ in range(size)]

    # 圆角矩形背景（占满整个图标，留少量边距）
    margin = max(1, size // 16)
    radius = size // 5
    x0, y0, x1, y1 = margin, margin, size - margin, size - margin

    # 书签多边形（以中心为原点，相对于 size）
    cx = cy = size / 2
    w = size * 0.36   # 书签宽度
    h = size * 0.46   # 书签高度
    notch = size * 0.16  # 底部 V 缺口深度
    bookmark_poly = [
        (cx - w / 2, cy - h / 2),       # 左上
        (cx + w / 2, cy - h / 2),       # 右上
        (cx + w / 2, cy + h / 2 - notch),  # 右下（缺口起点）
        (cx, cy + h / 2 - notch / 2),   # V 缺口顶点
        (cx - w / 2, cy + h / 2 - notch),  # 左下
    ]

    for y in range(size):
        for x in range(size):
            if in_rounded_rect(x, y, x0, y0, x1, y1, radius):
                color = list(BG_COLOR)
                if point_in_polygon(x, y, bookmark_poly):
                    color = list(FG_COLOR)
                pixels[y][x] = tuple(color)
    return pixels

def main():
    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icons')
    os.makedirs(out_dir, exist_ok=True)
    sizes = [16, 32, 48, 128]
    for s in sizes:
        px = draw_icon(s)
        data = make_png(s, s, px)
        path = os.path.join(out_dir, 'icon{}.png'.format(s))
        with open(path, 'wb') as f:
            f.write(data)
        print('生成: {} ({} bytes)'.format(path, len(data)))
    print('完成！共生成 {} 个图标'.format(len(sizes)))

if __name__ == '__main__':
    main()

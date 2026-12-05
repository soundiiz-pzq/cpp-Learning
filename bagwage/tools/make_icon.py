# -*- coding: utf-8 -*-
"""生成 bagwage 的应用图标（多尺寸 .ico + 预览 png）。

图标含义：蓝色圆角底 + 白色书包 + 金色硬币。
只依赖 Pillow，运行方式：
    python tools/make_icon.py
产物：
    resources/app.ico   (16/24/32/48/64/128/256)
    resources/app.png   (256，用于文档预览)
"""

import os
from PIL import Image, ImageDraw

SIZE = 1024          # 先画大图再缩小，避免锯齿
OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "resources")


def lerp(a, b, t):
    return int(round(a + (b - a) * t))


def make_base():
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))

    # 对角渐变底：上左 #3B82F6 → 下右 #1E3A8A
    grad = Image.new("RGBA", (SIZE, SIZE))
    gd = ImageDraw.Draw(grad)
    top = (59, 130, 246)
    bottom = (23, 55, 135)
    for y in range(SIZE):
        for_t = y / (SIZE - 1)
        # 近似对角：越往下越深，同时左侧略亮
        gd.line([(0, y), (SIZE, y)], fill=(
            lerp(top[0], bottom[0], for_t),
            lerp(top[1], bottom[1], for_t),
            lerp(top[2], bottom[2], for_t),
            255))
    mask = Image.new("L", (SIZE, SIZE), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, SIZE - 1, SIZE - 1], radius=int(SIZE * 0.2), fill=255)
    img.paste(grad, (0, 0), mask)

    d = ImageDraw.Draw(img)

    # 底部柔光，避免整块纯色显得平
    glow = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    gdd = ImageDraw.Draw(glow)
    gdd.ellipse([-SIZE * 0.25, SIZE * 0.55, SIZE * 1.25, SIZE * 1.35],
                fill=(255, 255, 255, 26))
    img.alpha_composite(Image.composite(glow, Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0)), mask))

    # 书包阴影
    d = ImageDraw.Draw(img)
    body = [(268, 452), (756, 452), (806, 862), (218, 862)]
    shadow = [(x + 14, y + 20) for x, y in body]
    d.polygon(shadow, fill=(10, 24, 60, 90))

    # 提手（白色描边弧）
    d.arc([350, 258, 674, 620], start=180, end=360, fill=(255, 255, 255, 255), width=62)

    # 书包主体
    d.polygon(body, fill=(255, 255, 255, 255))
    # 主体上的淡蓝翻盖线
    d.line([(300, 520), (724, 520)], fill=(219, 234, 254, 255), width=18)

    # 金色硬币
    coin = [566, 668, 806, 908]
    d.ellipse([coin[0] + 10, coin[1] + 12, coin[2] + 10, coin[3] + 12], fill=(120, 82, 10, 80))
    d.ellipse(coin, fill=(251, 191, 36, 255))
    d.ellipse(coin, outline=(245, 158, 11, 255), width=16)
    # 硬币上的 ¥：两撇 + 竖线 + 两横
    cx = (coin[0] + coin[2]) // 2
    cy = (coin[1] + coin[3]) // 2
    ink = (146, 64, 14, 255)
    d.line([(cx - 62, cy - 70), (cx, cy - 8)], fill=ink, width=16)
    d.line([(cx + 62, cy - 70), (cx, cy - 8)], fill=ink, width=16)
    d.line([(cx, cy - 14), (cx, cy + 72)], fill=ink, width=16)
    d.line([(cx - 44, cy + 12), (cx + 44, cy + 12)], fill=ink, width=14)
    d.line([(cx - 44, cy + 42), (cx + 44, cy + 42)], fill=ink, width=14)

    return img


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    base = make_base()

    sizes = [16, 24, 32, 48, 64, 128, 256]
    frames = [base.resize((s, s), Image.LANCZOS) for s in sizes]
    ico = os.path.join(OUT_DIR, "app.ico")
    frames[-1].save(ico, format="ICO", sizes=[(s, s) for s in sizes])
    base.resize((256, 256), Image.LANCZOS).save(os.path.join(OUT_DIR, "app.png"))
    print("wrote", ico)


if __name__ == "__main__":
    main()

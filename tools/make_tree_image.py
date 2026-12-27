"""Render the end-game crafting tree as a dark tech-style infographic PNG."""
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 900
REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
BOLD = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
MED = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"

def f(path, size):
    return ImageFont.truetype(path, size)

# Palette
BG_TOP = (13, 21, 36)
BG_BOT = (19, 31, 54)
CARD_BG = (23, 34, 56, 235)
CARD_BORDER = (44, 61, 92, 255)
LINE = (63, 110, 168, 230)
TITLE = (232, 241, 255)
SUB = (159, 180, 212)
CHILD = (176, 196, 224)
GOLD = (255, 214, 107)
GOLD_BG = (60, 48, 20, 200)

img = Image.new("RGB", (W, H), BG_TOP)
d = ImageDraw.Draw(img, "RGBA")

# Vertical gradient background
for y in range(H):
    t = y / H
    r = int(BG_TOP[0] + (BG_BOT[0] - BG_TOP[0]) * t)
    g = int(BG_TOP[1] + (BG_BOT[1] - BG_TOP[1]) * t)
    b = int(BG_TOP[2] + (BG_BOT[2] - BG_TOP[2]) * t)
    d.line([(0, y), (W, y)], fill=(r, g, b))

# Subtle dot grid
for gx in range(0, W, 40):
    for gy in range(0, H, 40):
        d.point((gx, gy), fill=(255, 255, 255, 12))

# Title
d.text((W / 2, 34), "终极目标：创造元件 · 合成路线树", font=f(BOLD, 30), fill=TITLE, anchor="mm")
d.text((W / 2, 72), "AE2 Lithography · Crafting Element Progression Tree", font=f(MED, 15), fill=SUB, anchor="mm")

# Root node
root_w, root_h = 320, 68
root_x, root_y = (W - root_w) / 2, 108
d.rounded_rectangle([root_x, root_y, root_x + root_w, root_y + root_h], 12, fill=GOLD_BG, outline=GOLD, width=3)
d.text((W / 2, root_y + 24), "创造元件", font=f(BOLD, 26), fill=GOLD, anchor="mm")
d.text((W / 2, root_y + 50), "Creative Element", font=f(MED, 14), fill=(230, 210, 160), anchor="mm")

# Cards: (col, row, title, en, children)
cards = [
    (0, 0, "Mk.III 主板 · 15 家族", "Boards · 15 families",
     ["└─ Mk.I → Mk.II → Mk.III", "└─ 裸片 + 电路板 ← 晶圆链"]),
    (0, 1, "创造升级", "Creative Upgrade",
     ["└─ 超频 · 并行 · 节能", "└─ 节流 · 扩容 · 富集"]),
    (0, 2, "并行 / 存储阵列 Mk.III", "Parallel / Memory Array",
     ["└─ 合成核心 · 阵列 Mk.II ← Mk.I"]),
    (1, 0, "五种光刻裸片", "Five Lithography Dies",
     ["└─ 逻辑 · 存储 · 光子 · 量子 · 加速", "└─ ← 晶圆链（光刻）"]),
    (1, 1, "晶石构件 ×3 + 熔光合金", "Components + Inferno Alloy",
     ["└─ 精炼锭 ← 四种粗矿链"]),
    (1, 2, "中介板 · HDI PCB · 基板", "Interposer · HDI · Substrate",
     ["└─ 晶圆 + 电路板"]),
]

card_w, card_h = 500, 150
col_x = [80, 700]
row_y = [250, 430, 610]
centers = []

# Connector trunk from root
trunk_y = 200
d.line([(W / 2, root_y + root_h), (W / 2, trunk_y)], fill=LINE, width=3)

for col, row, title, en, children in cards:
    x = col_x[col]
    y = row_y[row]
    cx = x + card_w / 2
    centers.append((cx, y))
    # connector
    d.line([(cx, trunk_y), (cx, y)], fill=LINE, width=3)
    # card
    d.rounded_rectangle([x, y, x + card_w, y + card_h], 14, fill=CARD_BG, outline=CARD_BORDER, width=2)
    d.text((x + 24, y + 24), title, font=f(BOLD, 21), fill=TITLE, anchor="lm")
    d.text((x + 24, y + 54), en, font=f(MED, 14), fill=SUB, anchor="lm")
    cy = y + 88
    for ch in children:
        d.text((x + 24, cy), ch, font=f(REG, 17), fill=CHILD, anchor="lm")
        cy += 28

# Horizontal trunk line linking the two columns at trunk_y
d.line([(col_x[0] + card_w / 2, trunk_y), (col_x[1] + card_w / 2, trunk_y)], fill=LINE, width=3)

# Footer
d.text((W / 2, 830), "123 光刻 · 30 化学品合成 · 113 工作台配方 ｜ Minecraft 1.21.1 · NeoForge · AE2",
       font=f(REG, 15), fill=SUB, anchor="mm")

img.save("/home/user/Doubao/chats/38460803055949314/ae2-lithography/docs/recipe_tree.png")
print("saved docs/recipe_tree.png", img.size)

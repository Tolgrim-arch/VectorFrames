"""Look of motosierra: a night in a pine forest. Orange is the machine, honey is the wood, cyan is only the edge that cuts, red is what stops or burns."""

from vectorframes.pulse import Paint, Theme

LINE = "#06161a"
SKY = ("#081c20", "#0c2a2c", "#123b39", "#1b5049")
DEEP = ("#07181f", "#0b2430", "#113343", "#1a4557")
EMBER = ("#1b1020", "#2c1626", "#431f2b", "#5e2c30")

MATERIALS = {
    "orange": Paint(("#7a1f12", "#c23c12", "#f0641a", "#ff8f35", "#ffc27a"), shine=0.25),
    "cream": Paint(("#6d6a72", "#a9a39b", "#d9d1bd", "#f4ecd6", "#fffaf0"), shine=0.2),
    "black": Paint(("#0d1a20", "#1a2a32", "#2b3f49", "#47616c"), shine=0.3),
    "steel": Paint(("#25404c", "#4c6c78", "#84a3aa", "#bfd3d2", "#f4fbf6"), shine=0.7),
    "dull": Paint(("#1c3039", "#34505b", "#557682", "#7f9fa6"), shine=0.4),
    "brass": Paint(("#5c3512", "#9a641c", "#cf9630", "#f2c45a", "#ffe9a6"), shine=0.4),
    "edge": Paint(("#1fa7b8", "#45d8dc", "#9ff6ee", "#eafffb"), shine=0.4, glow=0.25),
    "red": Paint(("#5e1424", "#a32030", "#df3a35", "#ff6a50", "#ffa58a")),
    "bark": Paint(("#26160f", "#432618", "#643a21", "#86522c", "#a87040")),
    "wood": Paint(("#8a4f22", "#bd7a34", "#e2a34e", "#f5c878", "#ffe6ad")),
    "ring": Paint(("#7a4018", "#a9662a", "#c98842", "#dda558")),
    "chip": Paint(("#c98a3a", "#f0bb62", "#ffdf98", "#fff6d4")),
    "moss": Paint(("#0b2422", "#12352d", "#1c4a38", "#2c6345")),
}

THEME = Theme(paper="#fbf0d8", ink="#0e2429", accent="#e2511a", second="#1c8c95", frame="#b9781f", frame_light="#ffcf5c", dark="#06161a", light="#fff4dc",
              lcd="#a6f0b8", lcd_ink="#0f4a34", stripes=("#ffc42e", "#16282e"))
STYLEFRAMES = {}

"""Build data/champions.json and data/aw-season-71.json from the raw text sources in data/raw.
Run: python3 scripts/build_data.py
"""
import json, re, sys, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"

def key(n):
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", n.lower())

champs = []
for line in (RAW / "champs.txt").read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    name, cls, date = line.split("|")
    champs.append({"name": name, "cls": cls, "released": None if date == "coming" else date,
                   "upcoming": date == "coming", "imm": {}, "abil": {}, "atk": None, "def": None})
by = {key(c["name"]): c for c in champs}

ALIAS = {
    "shehulk": "She-Hulk", "spiderpunk": "Spider-Punk", "immortalabomination": "Abomination (Immortal)",
    "immortalhulk": "Hulk (Immortal)", "antman": "Ant-Man", "joaquintorresfalcon": "Falcon (Joaquín Torres)",
    "spiderman2099": "Spider-Man 2099", "yellowjacket": "Yellowjacket", "modok": "M.O.D.O.K.",
    "captainamericaclassic": "Captain America", "drbong": "Doctor Bong", "hitmonkey": "Hit-Monkey",
    "aegon": "Ægon", "frankencastle": "Franken-Castle", "blackpantherclassic": "Black Panther",
    "magnetoogredsuit": "Magneto", "magnetomarvelnow": "Magneto (House of X)",
    "negasonicwarhead": "Negasonic Teenage Warhead", "stormpyramidx": "Storm (Pyramid X)",
    "x23": "Wolverine (X-23)", "starkspidey": "Spider-Man (Stark Enhanced)", "hulkbuster": "Hulkbuster",
    "infamousironman": "Iron Man (Infamous)", "ironmaniw": "Iron Man (Infinity War)",
    "hobgoblin": "Hobgoblin (Phil Urich)", "starlord": "Star-Lord", "kang": "Kang the Conqueror",
    "captainmarvelmovie": "Captain Marvel", "spidermansymbiote": "Spider-Man (Symbiote)",
    "airwalker": "Air-Walker", "kamalakhan": "Ms. Marvel (Kamala Khan)",
    "blackwidowcv": "Black Widow (Claire Voyant)", "spidermansupreme": "Spider-Man (Supreme)",
    "wolverineweaponx": "Wolverine (Weapon X)", "mrsinister": "Mister Sinister",
    "spiderwoman": "Spider-Woman (Jessica Drew)", "blackwidowclassic": "Black Widow",
    "spiderslayer": "Spider-Slayer (J. Jonah Jameson)", "stature": "Cassie Lang",
    "stormclassic": "Storm",
}

missing = set()
def find(n):
    k = key(n)
    if k in by:
        return by[k]
    if k in ALIAS:
        return by[key(ALIAS[k])]
    missing.add(n)
    return None

# Immunities: "Immunity=Name|Name@Synergy partners"
for line in (RAW / "imm.txt").read_text(encoding="utf-8").splitlines():
    imm, rest = line.split("=", 1)
    for item in rest.split("|"):
        name, _, syn = item.partition("@")
        c = find(name)
        if c:
            c["imm"][imm] = syn or True

# Ability tags: "tag=Name~note|Name"
for line in (RAW / "abil.txt").read_text(encoding="utf-8").splitlines():
    tag, rest = line.split("=", 1)
    for item in rest.split("|"):
        name, _, note = item.partition("~")
        c = find(name)
        if c:
            c["abil"][tag] = note or True

# Tiers: "A|S+|names..." (A = attack, D = defense)
for line in (RAW / "tiers.txt").read_text(encoding="utf-8").splitlines():
    side, tier, *names = line.split("|")
    for n in names:
        c = find(n)
        if c:
            c["atk" if side == "A" else "def"] = tier

# Starter threat profiles for well-known defenders (community knowledge, not from a single source).
PROFILES = {
    "Wolverine": ["Bleed"], "Wolverine (X-23)": ["Bleed"],
    "Wolverine (Weapon X)": ["Bleed"], "Old Man Logan": ["Bleed"],
    "Sabretooth": ["Bleed"], "Blade": ["Bleed"], "Black Panther": ["Bleed"], "Black Panther (Civil War)": ["Bleed"],
    "Elektra": ["Bleed"], "Moon Knight": ["Bleed"], "Guillotine": ["Bleed"], "Morningstar": ["Bleed"],
    "Corvus Glaive": ["Bleed"], "Punisher": ["Bleed"], "Ronin": ["Bleed"], "Hawkeye": ["Bleed"],
    "Iceman": ["Coldsnap", "Frostbite"], "Human Torch": ["Incinerate"], "Sunspot": ["Incinerate"],
    "Red Hulk": ["Incinerate"], "Phoenix": ["Incinerate"], "Electro": ["Shock"], "Winter Soldier": ["Shock"],
    "Abomination": ["Poison"], "Scorpion": ["Poison"],
    "Spider-Man (Classic)": ["Evade"], "Spider-Man (Miles Morales)": ["Evade"], "Spider-Gwen": ["Evade"],
    "Spider-Man (Stark Enhanced)": ["Evade"], "Silk": ["Evade"], "Nightcrawler": ["Evade"], "Hit-Monkey": ["Evade"],
    "Domino": ["Miss"], "Black Cat": ["Miss"], "Ghost": ["Miss"],
    "Juggernaut": ["Unstoppable"], "Unstoppable Colossus": ["Unstoppable"], "Rhino": ["Unstoppable"],
}
for n, threats in PROFILES.items():
    c = find(n)
    if c:
        c["threats"] = threats


(ROOT / "data" / "champions.json").write_text(json.dumps(champs, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")

# Alliance War Season 71
nodes = []
for line in (RAW / "aw71.txt").read_text(encoding="utf-8").splitlines():
    if not line.strip() or line.startswith("#"):
        continue
    mp, node, sec, boost, buffs, defs = line.split("|")
    cb, hb = boost.split("/")
    dl = [] if defs == "*" else [find(d)["name"] for d in defs.split(";") if find(d)]
    nodes.append({"map": mp, "node": int(node), "section": sec, "championBoost": int(cb), "healthBoost": int(hb),
                  "buffs": buffs.split(";"), "defenders": dl, "summonerSelected": defs == "*"})
node_text = {}
for line in (RAW / "node-descriptions.tsv").read_text(encoding="utf-8").splitlines():
    if not line.strip() or line.startswith("#"):
        continue
    name, desc = line.split("\t", 1)
    node_text[name] = {"text": desc.lstrip("~"), "approx": desc.startswith("~")}
aw = {"season": 71, "defenseTactic": "Genesis 2026", "attackTactic": "Coda 2026",
      "preSeasonStart": "2026-11-04", "seasonStart": "2026-11-18",
      "source": "https://playcontestofchampions.com/news/alliance-war-season-71/", "checked": "2026-12-08",
      "defenseTacticChampions": ["Sersi", "Vision (Aarkus)", "Gorr", "Captain Marvel", "Super-Skrull", "Gwenom", "Hyperion", "Terrax", "Galan", "Imperiosa", "Silver Surfer", "Onslaught", "Professor X", "Jean Grey", "Magneto (House of X)", "Bishop", "Colossus (Age of Apocalypse)", "Beast", "Colossus", "Domino", "Iceman", "Storm", "Cyclops (Blue Team)"],
      "attackTacticChampions": ["Doctor Doom", "Ghost Rider (Robbie Reyes)", "Kushala", "Purgatory", "Magik", "Agatha Harkness", "Scarlet Witch", "Diablo", "Dragon Man", "Mephisto", "White Tiger", "Wong", "Iron Man (Infamous)", "Star-Lord (Kitty Pryde)", "Jack O'Lantern", "Omega Sentinel", "Shuri", "Peni Parker", "Mysterio", "Lady Deathstrike", "Iron Man (Infinity War)", "Iron Man", "The Maker", "Sentinel"],
      "nodes": nodes, "nodeText": node_text,
      "nodeTextSource": "https://marvel-contestofchampions.fandom.com/wiki/Node"}
(ROOT / "data" / "aw-season-71.json").write_text(json.dumps(aw, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
print(len(champs), "champions,", len(nodes), "AW nodes")

# Extra reference data (rank-up costs, ...) -> data/extra.json
extra = {}
rk_path = RAW / "rankup.txt" if "RAW" in globals() else ROOT / "data" / "raw" / "rankup.txt"
if rk_path.exists():
    ru = {}
    for line in rk_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        rar, frm, rest = line.split("|", 2)
        r = ru.setdefault(rar, {"max": 0, "steps": {}})
        if frm == "max":
            r["max"] = int(rest)
            continue
        items = []
        for part in rest.split(";"):
            n, what = part.strip().split(" x ")
            _, tier, kind = what.split()
            items.append([int(n), int(tier), kind])
        r["steps"][frm] = items
    extra["rankup"] = ru
    extra["rankupSource"] = "https://marvel-contestofchampions.fandom.com/wiki/Upgrading"
(ROOT / "data" / "extra.json").write_text(json.dumps(extra, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
print("extra:", ", ".join(extra) or "none")

# Masteries -> data/extra.json
ms_path = ROOT / "data" / "raw" / "masteries.txt"
if ms_path.exists():
    ms, presets = [], []
    for line in ms_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        if parts[0] == "preset":
            presets.append({"name": parts[1], "ranks": {k.strip(): int(v) for k, v in (x.split("=") for x in parts[2].split(","))}})
            continue
        tree, name, mx, req, cost, eff = parts
        ms.append({"tree": tree, "name": name, "max": int(mx), "req": req, "cost": cost, "effect": eff})
    names = {m["name"] for m in ms}
    for m in ms:
        if m["req"] and not m["req"].endswith(" pts") and m["req"] not in names:
            print("mastery prerequisite not found:", m["req"])
    for p in presets:
        for k in p["ranks"]:
            if k not in names:
                print("preset mastery not found:", k)
    extra["masteries"] = ms
    extra["masteryPresets"] = presets
    extra["masteryPoints"] = 63
    (ROOT / "data" / "extra.json").write_text(json.dumps(extra, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
    print("masteries:", len(ms), "presets:", len(presets))

# Optional: ability summaries (MCOC-20) and synergies (MCOC-14) -> data/extra.json
sm_path = ROOT / "data" / "raw" / "summaries.txt"
if sm_path.exists():
    extra["summaries"] = {}
    for line in sm_path.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#") and "|" in line:
            n, txt = line.split("|", 1)
            extra["summaries"][n.strip()] = txt.strip()
sy_path = ROOT / "data" / "raw" / "synergies.txt"
if sy_path.exists():
    extra["synergies"] = []
    for line in sy_path.read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#") and line.count("|") >= 2:
            host, partners, effect = [field.strip() for field in line.split("|", 2)]
            champ = find(host)
            partner_groups = []
            for group in partners.split(";"):
                members = [find(name.strip()) for name in group.split("+")]
                if all(members):
                    partner_groups.append([member["name"] for member in members])
            if champ and partner_groups:
                extra["synergies"].append({
                    "champ": champ["name"],
                    "partners": list(dict.fromkeys(name for group in partner_groups for name in group)),
                    "partnerGroups": partner_groups,
                    "effect": effect,
                })

# Champion portraits use a fixed CDN base in the app. Store only relative paths.
portrait_path = RAW / "portraits.txt"
if portrait_path.exists():
    portraits = {}
    for line in portrait_path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, path = line.split("|", 1)
        if not re.fullmatch(r"[a-f0-9]/[a-f0-9]{2}/[\w.%\-]+_portrait\.png", path, re.ASCII):
            raise ValueError(f"Invalid portrait path for {name}: {path}")
        champion = find(name)
        if champion:
            portraits[champion["name"]] = path
    extra["portraits"] = portraits
# Prestige values (MCOC-25): Name|stars|rank|sig0|sig100|sig200
prestige_path = RAW / "prestige.txt"
if prestige_path.exists():
    prestige = {}
    for line in prestige_path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        name, stars, rank, *vals = [x.strip() for x in line.split("|")]
        champion = find(name)
        if champion:
            prestige.setdefault(champion["name"], {})[f"{stars}-{rank}"] = [int(v) for v in vals]
    extra["prestige"] = prestige
    extra["prestigeSource"] = "https://www.mcocguideblog.com/2026/08/mcoc-prestige-list-chart-calculator.html"
(ROOT / "data" / "extra.json").write_text(json.dumps(extra, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")

if missing:
    print("UNMATCHED:", sorted(missing), file=sys.stderr)

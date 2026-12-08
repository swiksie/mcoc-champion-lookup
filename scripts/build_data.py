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



VERIFIED_PROFILES = {
    "Ant-Man (Future)": (["Disintegrate","Power Drain","Stun"],
        "Watch the Power Detonation timer and the Glancing that can punish combo enders.", "https://www.mcocvault.com/champions/antman_future"),
    "Arnim Zola": (["Disintegrate"],
        "At high ESP charges, Zola can inflict Sleep before a basic hit lands. His defender Cowardice makes specials much weaker.", "https://www.mcocvault.com/champions/arnimzola"),
    "Bullseye": (["Bleed","Evade"],
        "Instant Bleeds punish evaded attacks and Dexterity against specials. Bleed immunity and an Evade answer address different parts of the fight.", "https://www.mcocvault.com/champions/bullseye"),
    "Captain Britain": (["Neuroshock"],
        "Special power drain can remove Safeguard. Avoid feeding her Neuroshock through Purify, Cleanse, Bleed or Shock.", "https://www.mcocvault.com/champions/captainbritain"),
    "Enchantress": (["Power Steal","Stun"],
        "Handle her spell removal conditions as she casts each spell. A single immunity does not bypass the spell system.", "https://www.mcocvault.com/champions/enchantress"),
    "Heimdall": (["Auto-Block","Unstoppable","Lots of buffs"],
        "Auto-Block is a well-timed block while True Strike is active. More buffs or personal passives increase his defender Auto-Block chance.", "https://www.mcocvault.com/champions/heimdall"),
    "High Evolutionary": (["Auto-Block","Reverse Control"],
        "Alternate basic attack types to avoid triggering Auto-Block. While inside his field, a non-damaging debuff can trigger reversed controls.", "https://www.mcocvault.com/champions/highevolutionary"),
    "Jean Grey": (["Reverse Control","Neuroshock","Stun"],
        "The Force Field can inflict Delirium when depleted. Purifying debuffs can help her rebuild pressure.", "https://www.mcocvault.com/champions/jeangrey_current"),
    "Kindred": (["Power Steal"],
        "Infestation feeds a close-range Degeneration aura. Punish recovery after a special to pause charge gain, and watch for the awakened low-health Root.", "https://www.mcocvault.com/champions/kindred"),
    "Korg": (["Unstoppable","Bleed","Armor Break"],
        "Energy hits avoid his awakened Rock Shield retaliation. Manage Crowd Excitement to limit his Unstoppable and Unblockable window.", "https://www.mcocvault.com/champions/korg"),
    "Maestro": (["Stun"],
        "Watch for Glancing and Root during Superior Rage. Atrophy can prevent the Root from his special.", "https://www.mcocvault.com/champions/maestro_trophy"),
    "Mojo": (["Stun"],
        "His Anti-Life Field punishes the expiration or removal of your buffs with Degeneration. Favor attackers who can fight with few buffs.", "https://www.mcocvault.com/champions/mojo"),
    "Nick Fury": (["Bleed","Stun"],
        "Plan for the second life when awakened. At higher Tactical Charges, some of Fury's attacks can become Unblockable.", "https://www.mcocvault.com/champions/nickfury"),
    "Nico Minoru": (["Miss","Poison"],
        "Her defender spell blocks your buffs. Special 1 can leave her Invisible, and her Poison can become Acid Burn against Cosmic opponents.", "https://www.mcocvault.com/champions/nicominoru"),
    "Onslaught": (["Reverse Control","Neuroshock","Stun"],
        "Prepare for Delirium on Special 2. Purify or immunity can bring some of his debuffs back as passives.", "https://www.mcocvault.com/champions/onslaught"),
    "Photon": (["Miss","Petrify"],
        "Pure Light makes her specials harder to handle. After Special 2 in Pure Light, let Untouchable expire or use a Miss counter.", "https://www.mcocvault.com/champions/photon"),
    "Red Skull": (["Auto-Block","Unstoppable","Shock","Lots of buffs"],
        "Special 1 gives Auto-Block, while Special 2 gives Unstoppable. Avoid hitting his block when his Armor Up effects are active.", "https://www.mcocvault.com/champions/redskull"),
    "Ruby Thursday": (["Auto-Block","Disintegrate","Rupture"],
        "Specials and rapid health loss can grant Auto-Block. Her counterattack triggers on basic hits, and Unblockable can trigger extra Disintegration.", "https://www.mcocvault.com/champions/rubythursday"),
    "Sentinel": (["Unstoppable","Shock","Incinerate","Heal Block"],
        "Avoid repeating the same attack into Sentinel to slow Analysis. His heavy can become briefly Unstoppable.", "https://www.mcocvault.com/champions/sentinel"),
    "Spider-Woman (Jessica Drew)": (["Evade","Shock","Power Sting"],
        "Her Fumble can prevent Dexterity during specials. Shock immunity alone does not stop her Power Sting from applying.", "https://www.mcocvault.com/champions/spiderwoman"),
    "Terrax": (["Armor Break","Stun"],
        "Create space during Rock Field. His Metal-specific power control immunities limit some Tech matchups.", "https://www.mcocvault.com/champions/terrax"),
    "The Serpent": (["Coldsnap","Lots of buffs"],
        "True Focus can stop Dexterity against his specials. His defensive Dread ramp and survival effect need a separate plan.", "https://www.mcocvault.com/champions/serpent"),
    "Thing": (["Unstoppable"],
        "Manage the 15 Rock Stack threshold by baiting a special or feeding hits into block. His Nullify and Stagger immunity makes Slow or Halt more useful.", "https://www.mcocvault.com/champions/thing"),
    "Yelena Belova": (["Bleed"],
        "During Elimination, Light and Heavy attacks can trigger Reversal and instant Bleeds. Keep track of her combo and favor safe punish windows.", "https://www.mcocvault.com/champions/yelenabelova"),
    "Bishop": (["Incinerate","Stun"],
        "Avoid feeding Bishop excess energy hits or Prowess. Keep his Incinerate output in mind before baiting specials.", "https://www.mcocvault.com/champions/bishop"),
    "Ebony Maw": (["Miss","Power Steal"],
        "His Falter and guaranteed-critical protection can cause Miss. Keep an eye on his Focus while baiting specials.", "https://www.mcocvault.com/champions/ebonymaw"),
    "Hulkling": (["Lots of buffs"],
        "Plan for Indestructible and Unblockable buffs. He is immune to several common forms of power control.", "https://www.mcocvault.com/champions/hulkling"),
    "Hyperion": (["Lots of buffs","Incinerate","Stun"],
        "Respond to his Power Gain buffs before he reaches Special 3.", "https://www.mcocvault.com/champions/hyperion"),
    "Invisible Woman": (["Miss"],
        "Her invisibility causes attacks to Miss and can restore her Force Field when awakened.", "https://www.mcocvault.com/champions/invisiblewoman"),
    "Kitty Pryde": (["Miss","Incinerate"],
        "Kitty can Phase on a forward dash once she has enough Prowess. Wait out Phase or bring a Miss counter.", "https://www.mcocvault.com/champions/kittypryde"),
    "Knull": (["Reverse Control","Armor Break","Bleed","Unstoppable"],
        "Track Corruption and the awakening-dependent Unstoppable window.", "https://www.mcocvault.com/champions/knull"),
    "Mysterio": (["Miss","Poison","Power Drain","Heal Block"],
        "Do not attack recklessly into the Reflection Gas window after Special 1. Special 2 introduces Miss.", "https://www.mcocvault.com/champions/mysterio"),
    "Peni Parker": (["Auto-Block","Power Burn","Incinerate","Heal Block"],
        "Reduce the Sync-Shield by hitting her block before trying to push through Spider-Protocol.", "https://www.mcocvault.com/champions/peniparker"),
    "Rintrah": (["Unstoppable","Rupture"],
        "Avoid letting Rintrah build mystical charges near the wall. Knocking him down reduces his charges.", "https://www.mcocvault.com/champions/rintrah"),
    "Sersi": (["Lots of buffs","Incinerate","Stun"],
        "Sersi's Glancing can weaken damage windows. Her buffs sustain much of her defensive pressure.", "https://www.mcocvault.com/champions/sersi"),
    "Spot": (["Miss","Rupture"],
        "Once he has five Spots, a basic hit triggers Untouchable. A Miss can immediately inflict Rupture.", "https://www.mcocvault.com/champions/spot"),
    "Shuri": (["Miss","Shock"],
        "Her heavy charge can activate Untouchable. Plan for Shock and bait out that window before committing.", "https://www.mcocvault.com/champions/shuri"),
}
for name, (threats, note, source) in VERIFIED_PROFILES.items():
    champion = find(name)
    if champion:
        champion["threats"] = threats
        champion["profile"] = {"note": note, "source": source}


CATALOG_SOURCE = "https://marvel-contestofchampions.fandom.com/wiki/List_of_Champions"
KIT_SOURCE = "https://www.mcocguideblog.com/2017/05/champions-immune-to-bleed-poison-incinerate-coldsnap-shock-abilities.html"
VERIFIED_KITS = {
    "Bastion": "https://www.mcocvault.com/champions/bastion",
    "Blade (Stellar-Forged)": "https://www.mcocvault.com/champions/blade_stellar",
    "Carina": "https://www.mcocvault.com/champions/carina_white",
    "Cassandra Nova": "https://www.mcocvault.com/champions/cassandranova",
    "Falcon (Joaquín Torres)": "https://www.mcocvault.com/champions/falcon_joaquintorres",
    "Green Goblin (Stellar-Forged)": "https://www.mcocvault.com/champions/green_goblin_stellar",
    "Human Torch (Victorious)": "https://www.mcocvault.com/champions/humantorch_victorious",
    "Invisible Woman (Victorious)": "https://www.mcocvault.com/champions/invisiblewoman_victorious",
    "Mister Fantastic (Victorious)": "https://www.mcocvault.com/champions/mrfantastic_victorious",
    "Okoye": "https://www.mcocvault.com/champions/okoye",
    "Pixie": "https://www.mcocvault.com/champions/pixie",
    "Shatterstar": "https://www.mcocvault.com/champions/shatterstar",
    "Silver Samurai": "https://www.mcocvault.com/champions/silversamurai",
    "Spider-Man (Pavitr Prabhakar)": "https://www.mcocvault.com/champions/spiderman_pavitr",
    "Spider-Man Noir": "https://www.mcocvault.com/champions/spiderman_noir",
    "Star-Lord (Kitty Pryde)": "https://www.mcocvault.com/champions/starlord_kittypryde",
    "Star-Lord (Stellar-Forged)": "https://www.mcocvault.com/champions/starlord_stellar",
    "Thing (Victorious)": "https://www.mcocvault.com/champions/thing_victorious",
    "Wave": "https://www.mcocvault.com/champions/wave"
}

for champion in champs:
    champion["source"] = {"catalog": CATALOG_SOURCE, "kit": VERIFIED_KITS.get(champion["name"], KIT_SOURCE)}
    champion["dataGaps"] = []
    for field, label in (("released", "release date"), ("imm", "immunities"), ("abil", "ability counters")):
        if not champion[field]:
            champion["dataGaps"].append(label)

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
    rankup_costs = {}
    for line in rk_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        rar, frm, rest, *resources = line.split("|")
        if resources:
            if len(resources) != 3:
                raise ValueError(f"Invalid rank-up resources for {rar}★ R{frm}")
            rankup_costs.setdefault(rar, {})[frm] = [None if x == "?" else int(x) for x in resources]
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
    extra["rankupCosts"] = rankup_costs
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

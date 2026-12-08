# MCOC Champion Lookup

A fan-made helper for Marvel Contest of Champions. It is not affiliated with Kabam or Marvel, and it uses no game art, logos or branding.

## What it does

- **Immunities**: tick one or more immunities (Bleed, Poison, Incinerate, …) to see every champion who has all of them. Synergy-only immunities are marked.
- **Counter finder**: pick a defender, tick what the fight throws at you (debuffs, Evade, Unstoppable, Miss…), and get attackers ranked by immunities, ability counters, class advantage and attack tier.
- **Alliance War**: Season 71 node map for Easy/Normal, Intermediate, Heroic and Challenger, with node buffs, Saga defender pools, and the best attackers for a node + defender.
- **All champions**: a sortable table of all 340 playable champions (class, release date, attack and defense tier, immunities), plus a per-browser "my roster" star.

## Layout

```
data/raw/            hand-maintained source text (edit these)
  champs.txt         name|class|release date ("coming" if unreleased)
  imm.txt            Immunity=Name|Name@Synergy partner(s)
  abil.txt           abilityTag=Name~condition note
  tiers.txt          A|tier|names (attack) and D|tier|names (defense)
  aw71.txt           map|node|section|championBoost/healthBoost|buffs;…|defenders;… (* = player-placed)
scripts/build_data.py   raw text -> data/champions.json + data/aw-season-71.json
scripts/build_site.py   inlines the JSON into src/index.html -> dist/index.html
src/index.html       the app (plain HTML/CSS/JS, no build tools or frameworks)
dist/index.html      the built single-file site (commit it after rebuilding)
```

Build:

```
python3 scripts/build_data.py && python3 scripts/build_site.py
```

`build_data.py` prints any names it could not match. Add an alias to `ALIAS` in that script, or fix the spelling in the raw file.

## Data sources (checked 8 Dec 2026)

- Champion list, classes and release dates: the community MCOC wiki "List of Champions".
- Immunities and ability counters: the MCOC Guide Blog immunity chart (updated 4 Nov 2026).
- Attack and defense tiers: the MCOC Guide Blog tier list (December 2026). This is one writer's opinion.
- Alliance War Season 71 (pre-season 4 Nov, season 18 Nov 2026): the official Season 71 post on playcontestofchampions.com.
- Starter defender threat profiles (`PROFILES` in `build_data.py`) are general community knowledge, not from one source.

Known gaps: node descriptions only cover buffs whose effect is clear from the name, and newer champions (2025 to 2026) may be missing immunities or ability tags. Doctor Doom (Doomsday) and Doctor Doom (Stellar-Forged) are listed as coming in December 2026.

## Working on this repo

Claude and ChatGPT both work on this project. Tasks are tracked in Linear (team "mcoc website", project "MCOC Champion Lookup Site"). Move an issue to In Progress before you start it, and keep changes to one issue per branch or PR.

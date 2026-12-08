# MCOC Champion Lookup

A fan-made helper for Marvel Contest of Champions. It is not affiliated with Kabam or Marvel, and champion portraits are game artwork by Kabam and Marvel, hosted by the community MCOC wiki.

## What it does

- **Immunities**: tick one or more immunities and/or ability counters (True Accuracy, Ignores Evade, …) (Bleed, Poison, Incinerate, …) to see every champion who has all of them. Synergy-only immunities are marked.
- **Counter finder**: pick a defender, tick what the fight throws at you (debuffs, Evade, Unstoppable, Miss…), and get attackers ranked by immunities, ability counters, class advantage and attack tier.
- **Alliance War**: Season 71 node map for Easy/Normal, Intermediate, Heroic and Challenger, with node buff descriptions, Saga defender pools, the best attackers for a node + defender, and a "Plan this path" button that ranks attackers for every node on a path.
- **War planner**: assign battlegroup members to paths with three attackers each, see uncovered threats and open paths, and copy the plan as text.
- **All champions**: a sortable table of all 340 playable champions (class, release date, attack and defense tier, immunities), plus a "my roster" star.
- **Tier list**, **Releases** and **Class wheel**: tiers by class, a release timeline by month, and a class advantage wheel with top attackers of the winning class.
- **Compare**: two champions side by side (class matchup, tiers, immunities, ability counters), with differences highlighted.
- **Team builder**: check three attackers against a war path or chosen threats, see the gaps, and get picks to fill them.
- **Rank-up planner**: add planned rank ups (or one rank for the whole roster) and get total catalysts per tier and class. Data: `data/raw/rankup.txt` from the wiki Upgrading chart; historical gold and ISO-8 estimates are shown where available.
- **Prestige**: on the Rank-up tab, a top-30 prestige table at 7★ R5 (sig 0/100/200) and an estimate from your roster (average of up to 30 covered champions, with measured upgrades). Data: `data/raw/prestige.txt` from the MCOC Guide Blog list (Nov 2026); with verified 7★ A0 R4 and R5 anchors from the linked MCOC Help pages. Other ranks still need a source.
- **Ability summaries**: one or two sentences per champion in the detail dialog. Data: `data/raw/summaries.txt`, written in our own words from the MCOC Fandom wiki (CC BY-SA).
- **Masteries**: plan mastery points with presets, prerequisite checks, point budget and mastery core totals. Data: `data/raw/masteries.txt`.
- **My roster**: paste a list to import many champions at once (fuzzy name matching with preview). the champions you own with rarity, rank and signature level. Saved in the browser (localStorage `mcoc.roster`), with a copy/paste backup. Other tabs can filter to it, and it ranks your best war defenders.
- **Quick search and share codes**: the header box opens any champion, and "Copy share code" in the counter finder, compare and team builder copies a code that opens the same setup when pasted there. On a standalone site the same buttons copy a link with the selected champions and settings. Embedded previews use pasteable codes.

- **About**: every data source with its check date, plus known gaps. On phones the tabs become a grouped "Go to" menu.

## Layout

```
data/raw/            hand-maintained source text (edit these)
  champs.txt         name|class|release date ("coming" if unreleased)
  imm.txt            Immunity=Name|Name@Synergy partner(s)
  abil.txt           abilityTag=Name~condition note
  tiers.txt          A|tier|names (attack) and D|tier|names (defense)
  synergies.txt      host|partner groups|effect (; separates alternatives, + joins required partners)
  portraits.txt      name|relative portrait path on the MCOC wiki CDN
  node-descriptions.tsv  buff name<TAB>description (leading ~ = text from another level of that buff)
  rankup.txt         rarity|fromRank|count x Tier N Type; … (catalysts per rank up)
  prestige.txt       Name|stars|rank|sig0|sig100|sig200
  summaries.txt      Name|summary
  masteries.txt      tree|name|maxRank|prerequisite|unlock cost|effect, plus preset lines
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

- Starter synergies: [MCOC Help champion pages](https://www.mcoc.help/champions/), with source links in `data/raw/synergies.txt`. Rarity and stacking limits may need in-game confirmation.
- Champion portraits: [community MCOC wiki roster](https://marvel-contestofchampions.fandom.com/wiki/List_of_Champions).
- Champion list, classes and release dates: the community MCOC wiki "List of Champions".
- Immunities and ability counters: the MCOC Guide Blog immunity chart (updated 4 Nov 2026).
- Attack and defense tiers: the MCOC Guide Blog tier list (December 2026). This is one writer's opinion.
- Alliance War Season 71 (pre-season 4 Nov, season 18 Nov 2026): the official Season 71 post on playcontestofchampions.com.
- Node buff descriptions: the community MCOC wiki "Node" page.
- Starter defender threat profiles (`PROFILES` in `build_data.py`) are general community knowledge, not from one source.

Known gaps: a few node buffs have no description (read them in game), synergy data covers a starter set of champions, and newer champions (2025 to 2026) may be missing immunities or ability tags. Doctor Doom (Doomsday) and Doctor Doom (Stellar-Forged) are listed as coming in December 2026.

## Working on this repo

Claude and ChatGPT both work on this project. Tasks are tracked in Linear (team "mcoc website", project "MCOC Champion Lookup Site"). Move an issue to In Progress before you start it, and keep changes to one issue per branch or PR.

## Automated checks

Run `python3 scripts/check.py` before committing. It rebuilds the site in a temporary directory, catches unmatched champion names and invalid mastery references, and checks that all generated files match. GitHub Actions runs it on every push and pull request.

# Quest Online forum mechanics research

This document records historical gameplay evidence from the archived Quest Online forum and uses it to inform the design of an original RPG. The archive covers several versions with different rules. Treat the design proposals below as starting points for playtesting, and use original content and tuning.

## How to read the evidence

- **Version documentation** records a mechanic described by the release FAQ or a developer. It applies to the version under discussion.
- **Player observation** records a guide, a reported measurement, or a description of play. A single example can establish what a player saw without establishing a general formula.
- **Proposal or reported bug** records a design under discussion or behavior whose intended status is uncertain.
- **Design implication** describes a possible rule for the new game.

The local archive includes a June 2015 crawl and captures of earlier posts. A capture date tells us when a page was saved. Use the post date and explicit version references to place a mechanic in the game's history. The thread downloader processed 920 indexed URLs, of which 865 downloaded, 10 already existed, and 45 failed. URLs include pagination, message links, and duplicates. Some routes served a neighboring topic. The citations below identify the pages by their rendered titles. Findings about 2006 and 5.x should remain separate from what is verified for the Beta 4.4.1 client. See the [archive serving runbook](../runbooks/2026-12-19-serve-wayback-forum-locally.md).

## Combat and character stats

| Era and evidence | Finding | Limit |
| --- | --- | --- |
| 2006 player guide | Current HP reportedly scaled melee damage in proportion to maximum HP. The guide's example gives 75% damage at 75% HP. DEX affected first strike, fleeing, and training Dodge and Parry. The author gives roughly 72% of character level as the first-strike threshold and level plus one as the fleeing target. | No probability curves or controlled samples survive in the guide. The thresholds belong to this account of the early game. [In-depth Mage Guide][mage06] |
| 2006 player guide | Total DEF combined armor with roughly one percentage point per three points of DEF, including DEF modifiers. The reported mitigation ceiling was 95%. Racial starting INT reportedly determined natural MP growth per level. | The guide gives a specific early model. The 2007 forum discussion shows that defense was already being reconsidered. [In-depth Mage Guide][mage06], [New DEF formula][def] |
| 5.0 release FAQ | Weapon power multiplied STR. The FAQ's example is 20 STR with a 50% weapon for 10 base damage before defense. The monster display showed rare drop level, monster level, HP, STR, percentage and flat mitigation, and DEX. | The display leaves the order of flat and percentage mitigation open. [5.0 FAQ][faq] |
| 5.0 release FAQ | Players and monsters each had a baseline 5% dodge chance. A DEX advantage granted an additional dodge chance with a distinct combat message. | A player later proposed a ratio table while explicitly saying it had no sample data. The actual curve is unknown. [5.0 FAQ][faq], [Observed Formulas][obs] |
| 5.0 player measurements | The reported HP formula is `base HP + HP modifiers + 3 × (level − 1) + 0.5 × base DEF`. The author says equipment DEF did not increase HP through that term. The FAQ separately reports +0.5 HP per DEF point. | HP rounding, base values, and exact treatment of gear across patches are unknown. [Observed Formulas][obs], [5.0 FAQ][faq] |
| 5.0 player measurements | The author estimated monster mitigation at one tenth of level in percentage points up to 350, then one fifth per level above 350, subject to a reported 45% cap. Player mitigation was estimated at one tenth of total armor power. | The author speculates about a 50% player cap. Damage rounding, variance, and the order of operations remain unresolved. [Observed Formulas][obs] |
| 2009 fighter guide | The guide describes Contact as adding effective FOC for hit rolls, Quick Feet as adding effective DEF for dodge rolls, and Brute as trading FOC and INT for STR and DEF. Players disagreed on the best allocation because damage, survivability, potion use, and kills per minute pulled in different directions. | Build advice came from specific characters and equipment. Later references to FOC and DEF for hit and dodge should be read with their own version context. [Dlorak’s Brute build][brute] |
| 2009 weapon skill comparison | One player reported that Slash had a 3-second recovery and a 5% base miss rate. Raising weapon skill from 500 to 750 moved the displayed range from 27,994–34,216 to 28,444–34,766. The midpoint rose by 500, consistent with the reported +2 flat damage per point continuing above a percentage bonus cap. | This was a tooltip comparison on one character. The tooltip's percentage label also changed, so the actual combat cap still needs independent evidence. [Weapon Skills Cap][weapon] |

**Design implication.** Give the player separate feedback for initiative, misses, dodges, and damage absorbed. Start with a readable weapon power multiplier and tunable mitigation. Measure how defense changes survival and how offense changes time to kill. If injury also reduces damage, check whether the combination makes a losing fight unrecoverable before a player can react.

## Magic, recovery, and skill progression

| Era and evidence | Finding | Limit |
| --- | --- | --- |
| 2006 player guide | Casting in battle earned school XP, and the finishing spell earned additional XP. Freshly learned spells could fizzle without spending MP while allowing the monster to act. Raising school skill reportedly lowered the risk. | The guide describes training by use. Exact XP awards and fizzle curves are missing. A separate early thread reports that healing outside combat did not grant experience. [In-depth Mage Guide][mage06], [Healing out of battle][healing] |
| 2006 player guide | The guide describes fixed healing amounts or an early 1 HP per MP heal. Shield spells dealt recurring damage and reportedly stacked. Fast spells could allow multiple actions before the enemy responded, and two escape spells bypassed the normal DEX check. | These are early spell behaviors. Exact timing and stacking limits remain unknown. [In-depth Mage Guide][mage06] |
| 5.0 release FAQ | Players spent a pool of skill XP on a school. New spells unlocked every five school levels at release. A later report discusses training new schools or weapon skills by using them and describes a bug that prevented them from appearing for some players. | The missing skills report leaves the exact unlock predicate open. [5.0 FAQ][faq], [New skills bug][skills] |
| 5.0 FAQ and player measurements | Early Water and Earth attacks scaled with INT. Fire had high rank-based base damage, with a smaller INT contribution in player observations. Shadow returned some damage as HP. A player fitted basic Lightning to 0.25 × INT subject to a rank cap, with an exception at rank 1. | The FAQ summarizes Fire as independent of INT, while the player fit gives it a small contribution. This may reflect simplification or build differences. The formulas are estimates for basic spells. [5.0 FAQ][faq], [Observed Formulas][obs] |
| 5.0 player measurements | At level 47 with 183 base INT and +20 INT from gear, one player reported displayed Heal 1–6 values of 53, 56, 59, 63, 66, and 70 HP, for costs of 1, 2, 4, 5, 6, and 8 MP. The lowest rank offered the best HP per MP in that sample. | The values came from a spell list. The sample cannot isolate the effect of INT or establish a universal efficiency curve. It differs from the early guide's fixed healing description. [5.0 FAQ healing discussion][healsample] |
| 2009–2010 guides and reports | Hybrid spell builds traded damage consistency, miss risk, and self-damage. Players reported that the Fire/Water hybrid unlocked at 5 points in each school but scaled with Water alone. One player compared a narrower damage range for the hybrid with a wider range for a regular Water spell. | The one-school scaling was reported as a bug. A separate guide says damage caps fell away at rank 51, but the archive does not independently establish that threshold. [Hybrid Mage][hybrid], [Antipode report][antipode] |

**Design implication.** Give schools distinct roles through damage range, reliability, resource cost, and effects. Give a stronger heal a reason to exist even if a smaller heal is more MP efficient, such as recovering more HP before the next enemy action. Choose an explicit progression model for school XP and hybrid unlocks. Keep thresholds, costs, and skill caps in data so they can be tuned independently.

## Loot, economy, and multiplayer

| System | Historical evidence | Design implication |
| --- | --- | --- |
| Drop levels | One player reported more than 40 samples with drop item levels around 74.1–75% of monster level. Their samples did not show different drop levels from the same monster level. | Treat item level, equip requirement, rarity, and drop chance as separate fields. A level curve can support predictable progression while leaving rarity and stats variable. [Observed Formulas][obs] |
| Mining and equipment upgrades | The release FAQ describes mining rocky tiles and taking rare gear to a blacksmith for jewel siphoning. Later players reported that upgrades could beat naturally dropped Super gear. A developer described rare level as a budget for exchanging stat bonuses, with item power accounted for separately. | Give both crafted upgrades and rare drops a role. Track the power from upgrades separately so their expected value can be balanced against finding new equipment. [5.0 FAQ][faq], [Make Supers Super Again][supers] |
| Durability and recovery supplies | The original reporter challenged the proposed HP cap explanation because the broken gear only boosted STR. The cause of the heal remains unresolved (posts 25782–25790). A separate player saw a potion retain 197 of 200 units after relogging, while others reported unexpected depletion after longer absences (28324–28339). | Define how current resources adjust when maximums change, surface equipment breaks clearly, and persist remaining potion capacity. [Item breaking][breaking], [Potion bug][potion] |
| Boss rewards | Players described bosses dropping specific equipment, sometimes with both bonuses and penalties. First-kill XP and gold were suggested later. An earlier thread says a boss feature had been coded and tested and discusses binding, but its final binding rules are unclear. | Give bosses distinct rewards. Decide explicitly how a first clear differs from repeat clears and how boss gear compares with ordinary drops available at the same stage. [Bosses][bosses], [Boss drops][bossdrops] |
| Respecs | The 2010 discussion describes an all-points skill reset and a separate stat reallocation service whose price declined weekly. Reported prices are examples from individual players. | Let players revise a build, with clear costs and predictable rules. Consider separately how frequently a player should be able to switch between combat and gathering roles. [Skill Reset Price][respec] |
| PvP and corpses | Players discussed challenge auto-decline, tournaments, and the ability to recover one's own corpse while decline was enabled. Their discussion mixes descriptions of existing behavior with changes they wanted. | Define consent, safe areas, and corpse ownership before building incentives around PvP. [PK System][pvp] |
| Group rewards | A proposed two-player party model split XP and gold according to level share and considered need/greed loot rolls. The discussion leaves proximity and final behavior open. | Prototype co-op reward sharing separately from solo progression. Check how the split feels when players have very different levels. [Grouping][group] |

## What the follow-up posts clarify

Post numbers below identify the specific replies within each linked page. Some links use the forum’s next or previous topic navigation because that is how the archive captured the page.

### Encounters and recovery

- **Critical hits.** In October 2008 a player reported taking 1, 1, 89, then 1 damage. Dlorak identified unintended monster critical hits and announced a fix. This makes that sequence poor evidence for normal damage variance. Another player compared fights at distances 8,500 and 10,000, suggesting that distance helped players gauge danger. The discussion supplies no distance formula. [Damage update, posts 30394, 30396 and 30423][crit]
- **Meditation.** In October 2005 a new mage and an experienced player both described meditating after roughly four or five fights. The 2006 guide describes switching to cheaper spells to extend a trip. The fight count depends on the character and targets. It gives a measure of recovery frequency, while the time and amount restored remain unknown. [New player discussion, posts 5667 and 5722][meditate], [In-depth Mage Guide, post 10811][mage06]
- **Death and the bank.** A 2009 troubleshooting reply suggested dying to a monster to return to town. Other players describe losing carried money, competing to recover corpses, and risking another death during recovery. They recommended banking gold. The archive leaves the amount lost, corpse lifetime and ownership window open. One participant reports a level 150 minimum to start or enter a tournament. [Blank screen, post 34187][respawn], [PK System, posts 34281 and 34317][pvp]

**Design implication.** Track both fights per trip and time spent recovering. A player deciding to push farther needs to know what gold is at risk, where death will send them and how to retrieve lost resources. Distinguish exceptional damage in the combat log so a balance change can be diagnosed.

### Equipment, crafting and rewards

- **Repair service.** An October 2007 player experiment records fees, a queue count, pickup times and three returned items showing 100 durability. Later items appeared to share the second item's queue delay. Equipping recovered bonuses the inspection panel had omitted. The thread documents inconsistent timing and display behavior, leaving the intended service duration unresolved. [Repair items, post 24738][repair]
- **Jeweling risk.** Dlorak confirmed in January 2009 that failed upgrades could destroy gear and explicitly rejected the idea that repairing an item improved the odds. The same discussion announced a Super drop rate of one in 90,000 for a future version. The capture does not confirm deployment or define an eligible roll. [Make Supers Super Again, posts 32353, 32364 and 32432][supers]
- **Weapon comparison.** A change from 180 to 200 power adds 20 percentage points of STR. At fixed STR, that is about 11.1% more weapon damage before mitigation. A flat STR bonus can make the lower-power weapon preferable early on. Dlorak described this tradeoff explicitly. The percentage here is arithmetic based on the forum model. [Make Supers Super Again, posts 32420 and 32432][supers]
- **Repeat boss rewards.** A 2009 leaderboard discussion describes obtaining the same ring repeatedly. Players report costs of 3,000 HP and 2,000 MP in exchange for 150 in each other stat. One reply says boss gear could neither be sold nor jeweled. Another thread describes selling a boss item to a shop. Possible differences between trading and vendor sales, or between items, remain unresolved. [Top 50 Lists, posts 36908–36917][rank], [Boss drops, post 36920][bossdrops]

**Design implication.** Show how a weapon changes damage for the current character. Give upgrades explicit failure consequences. Decide separately whether an item can be traded, sold to a vendor, upgraded or equipped twice.

### Progression outside combat

- **Starting skills and discovery.** In August 2008 a player described choosing a starting race to obtain Shadow or Mining while skill discovery was broken. Other players reported needing a skill to appear in the tree before they could assign XP. This suggests separate steps for acquiring a skill and investing in it. The trigger for normal discovery remains uncertain. [New skills bug, posts 29893, 29902 and 30052][skills]
- **Mining as advancement.** In December 2008 a high-level player described relying almost entirely on mining to level because ordinary battles had become impractical. That account connects resource gathering with character advancement. It gives no rate or XP formula. [Bosses, post 31588][bosses]
- **Clans.** A November 2007 report describes a paid creation process, unique acronyms and a roster that supported adding and removing members. Jouser explicitly identifies version 4.4.7 as fixing the gold charge on a duplicate acronym. The reply leaves the other reported roster issues open. [Clan Building Bugs, posts 25575 and 25657][clan]
- **Visible milestones.** Players describe titles based on level and a final title at 900 in 2010. Build-dependent titles and a new milestone at 1,000 were suggestions. A separate boss leaderboard listed the character level at victory, giving players a reason to attempt difficult encounters early. [Titles, post 35100][titles], [One Thousand, posts 38114 and 38117][thousand], [Top 50 Lists, post 36929][rank]

**Design implication.** Compare gathering and fighting as ways to advance at several character levels. If one route dominates, check its rewards, resource costs and downtime. A low-level victory record rewards a different achievement from a high character level.

## Suggested design sequence

1. **Build one complete encounter loop.** An encounter should show the outcome of initiative and each action, consume resources, award XP and loot, and give the player a reason to decide whether to continue exploring or recover.
2. **Compare three original builds.** Try a weapon fighter, a durable fighter, and a spellcaster. Record turns per fight, HP and MP spent, recovery frequency, and differences between average and unlucky encounters. Use the historical build debates as questions to investigate.
3. **Add progression and loot together.** Tune character growth, school investment, drop eligibility, and equipment upgrades against the same encounter curve. Check that improving one system leaves meaningful choices in the others.
4. **Add higher stakes once the loop holds up.** Introduce named bosses, durability, co-op, and PvP as separate design decisions with clear rules for reward, failure, and recovery.

Open historical questions include the actual hit and initiative curves by version, how flat and percentage mitigation interact, monster stat and encounter generation, skill XP awards, loot probabilities, and final group or boss reward rules. When adding evidence, record the thread, post date, version if known, exact observation, and what the observation cannot settle.

[mage06]: http://127.0.0.1:8080/forum/index.php/topic,667.0.html
[def]: http://127.0.0.1:8080/forum/index.php?topic=1725.msg24927
[faq]: http://127.0.0.1:8080/forum/index.php?topic=2149.0
[obs]: http://127.0.0.1:8080/forum/index.php?topic=2170.msg28931
[brute]: http://127.0.0.1:8080/forum/index.php/topic,2748.0.html
[weapon]: http://127.0.0.1:8080/forum/index.php/topic,3057.0.html
[healing]: http://127.0.0.1:8080/forum/index.php?topic=1797.msg25607
[skills]: http://127.0.0.1:8080/forum/index.php?topic=2293.0
[healsample]: http://127.0.0.1:8080/forum/index.php?topic=2149.20
[hybrid]: http://127.0.0.1:8080/forum/index.php/topic,2740.0.html
[antipode]: http://127.0.0.1:8080/forum/index.php/topic,3143.0.html
[supers]: http://127.0.0.1:8080/forum/index.php/topic,2557.0.html
[breaking]: http://127.0.0.1:8080/forum/index.php?topic=1797.0;prev_next=next
[potion]: http://127.0.0.1:8080/forum/index.php?topic=2013.0
[bosses]: http://127.0.0.1:8080/forum/index.php?topic=2471.0
[bossdrops]: http://127.0.0.1:8080/forum/index.php/topic,3067.0.html
[respec]: http://127.0.0.1:8080/forum/index.php/topic,3120.0.html
[pvp]: http://127.0.0.1:8080/forum/index.php?topic=2816.msg34282
[group]: http://127.0.0.1:8080/forum/index.php?topic=3120.0;prev_next=prev

[crit]: http://127.0.0.1:8080/forum/index.php?topic=2360.0
[meditate]: http://127.0.0.1:8080/forum/index.php?topic=1654.0;prev_next=prev
[respawn]: http://127.0.0.1:8080/forum/index.php?topic=2799.msg34288
[repair]: http://127.0.0.1:8080/forum/index.php?topic=1647.0;prev_next=prev
[rank]: http://127.0.0.1:8080/forum/index.php/topic,3071.0/prev_next,next.html
[clan]: http://127.0.0.1:8080/forum/index.php?topic=1794.msg25740
[titles]: http://127.0.0.1:8080/forum/index.php/topic,2919.0.html
[thousand]: http://127.0.0.1:8080/forum/index.php/topic,3185.0.html

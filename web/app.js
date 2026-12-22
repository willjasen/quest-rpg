"use strict";

const status = document.querySelector("#status");
let playMode = null;
let nickname = "";
let encounterTimer = null;
let battleTurnTimer = null;
let encounterAvailable = true;
let battlePhase = "idle";
let battleScheduleGeneration = 0;
let battleScheduledActor = null;
let battleSchedulerSuspended = false;
let playerHealth = null;
let soloCharacter = null;
let soloBattle = null;
let monsterHealth = null;
let worldMap = null;
let mapImage = null;
let sprites = null;
let spriteNumber = 0;
let spriteDirection = 0;
let spriteFrame = 1;
let mapX = 0;
let mapY = 0;
let viewX = 0;
let viewY = 0;
let walking = null;
let queuedDirection = null;
let mapLoadError = "";
const heldDirections = new Set();
const tileSize = 32;
const playerColumn = 8;
const playerRow = 7;
const stepDuration = 180;
const grassTiles = new Set([5, 6, 146]);
const grassEncounterChance = 0.12;
// Standard2 tile membership recovered from native map setup at 0x4B4270.
const blockedTiles = new Set([
  0, 73, 74, 75, 1, 7, 8, 9, 10, 12, 13, 14, 15, 16, 17, 18, 19, 22, 24, 25,
  26, 27, 28, 29, 30, 31, 32, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44,
  45, 46, 47, 48, 55, 56, 57, 58, 59, 60, 67, 68, 69, 70, 71, 72, 76, 79,
  80, 81, 82, 83, 84, 87, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99, 100,
  101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 115, 116, 117,
  118, 122, 127, 128, 129, 130, 131, 132, 133, 134, 135, 137, 138, 139, 140,
  141, 142, 145, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 159,
  160, 163, 164, 165, 166, 167, 168, 170, 171, 172, 173, 174, 175, 176, 177,
  178, 179, 180, 181, 182, 185, 186, 187, 189, 190, 191, 192, 194, 195, 196,
  201, 202, 203, 204, 205, 206, 207, 208, 211, 212, 213, 214, 215, 216, 220,
  221, 222, 225, 226, 227, 228, 232, 234, 237, 238, 239, 240, 244, 245, 246,
  250, 251, 252, 257, 258, 259, 261, 265, 266, 269, 270, 271, 273, 274, 275,
  276, 277, 278, 279, 280, 281, 282, 283, 285, 286, 287, 289, 291, 292, 293,
  294, 299, 300, 301, 302, 303, 304, 305, 306, 310, 311, 312, 315, 316, 317,
  318, 322, 323, 324, 337, 338, 349, 350, 361, 362, 363, 364, 373, 374, 375, 376
]);
const soloEncounterTiles = new Set([
  5, 6, 73, 74, 85, 86, 113, 114, 125, 126, 161, 162, 339, 340, 341, 342,
  351, 352, 353, 354, 365, 366, 377, 378, 11, 20, 21
]);
const soloEncounterChance = 1 / 90;
const soloLocationTiles = new Map([
  [249, "mining"], [119, "armory"], [120, "armory"], [143, "armory"],
  [329, "witch"], [330, "barracks"]
]);
const soloNativeExitTargets = Object.freeze({
  mining: Object.freeze({ location: "The Mines", x: -426, y: -1447 }),
  witch: Object.freeze({ location: "Witch's Hovel", x: -60, y: -325 }),
});
const soloRestartNearTownTarget = Object.freeze({
  location: "RestartNearTown",
  x: -2890,
  y: -3036,
});
const soloLocations = {
  chest: { name: "Chest", automatic: true,
    description: "This chest screen is a provisional solo adaptation. Storage, items and gold transactions are not available.",
    destination: "Solo chest screen", destinationKind: "service",
    nativeExitTarget: null },
  mining: { name: "Mining", automatic: true,
    description: "The native entrance opens The Mines. Mining selection, timing and resource inventory are not implemented in solo play yet.",
    destination: "The Mines", destinationKind: "interior",
    nativeExitTarget: soloNativeExitTargets.mining },
  armory: { name: "Armory", automatic: true,
    description: "The native client opens the Armory here. Trading, equipment and prices are not implemented yet.",
    destination: "Armory service view", destinationKind: "service",
    nativeExitTarget: null },
  witch: { name: "Witch", automatic: true,
    description: "The Witch offers appearance changes, not a recovered spell shop. Appearance eligibility, selection and confirmation are not implemented in solo play yet.",
    destination: "Witch appearance service", destinationKind: "service",
    nativeExitTarget: soloNativeExitTargets.witch },
  barracks: { name: "Barracks", automatic: true,
    description: "The native Barracks entrance opens the clan log, not a recovered training service. Clan data and actions are not implemented in solo play yet.",
    destination: "Barracks clan log", destinationKind: "service",
    nativeExitTarget: null }
};
const SOLO_CHARACTER_RECORD = Object.freeze({
  id: "character.solo-starter",
  hp: 23,
  maxHp: 23,
  mp: 0,
  maxMp: 23,
  level: 1,
  strength: 1,
  defense: 1,
  dexterity: 1,
  intelligence: 1,
  unarmed: 1,
  dodge: 0,
  parry: 0,
  fixtureSource: "solo-recovered-rules",
});
const SOLO_SKILL_NAMES = Object.freeze({
  unarmed: "Unarmed",
  dodge: "Dodge",
  parry: "Parry",
});
const SUPPORTED_SOLO_ENEMIES = Object.freeze({
  slime: Object.freeze({
    id: "enemy.slime",
    name: "Slime",
    hp: 5,
    power: 1,
    fixtureSource: "solo-recovered-rules",
  }),
});
const enemyTurnPresentationDelay = 550;
const combatGaugeThreshold = 1;

// Native attack-record field +0x42 replaces the first signed-word counter.
// The second counter has no recovered application source; neither has a verified effect name.
function createBattleEffectCounters() {
  return { attackRecordDelay: 0, secondaryDelay: 0 };
}

function applyBattleEffectCounter(counters, field, value) {
  if (!Object.hasOwn(counters, field) || !Number.isInteger(value) ||
      value < -32768 || value > 32767) throw new RangeError("Invalid battle counter");
  if (value !== 0) counters[field] = value;
}

// Called only after an eventual scheduler readiness check. Native order gives
// the first positive counter priority over the every-third-iteration counter.
function tickBattleEffectCounters(counters, localIteration) {
  if (!Number.isSafeInteger(localIteration) || localIteration < 1) {
    throw new RangeError("Invalid scheduler iteration");
  }
  if (counters.attackRecordDelay > 0) {
    counters.attackRecordDelay -= 1;
    return true;
  }
  if (counters.secondaryDelay > 0 && localIteration % 3 === 0) {
    counters.secondaryDelay -= 1;
    return true;
  }
  return false;
}
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
loadMonsterGallery();
loadClientArtworkGallery();
loadRemainingClientResources();
const canvas = document.querySelector("#map");
const context = canvas.getContext("2d");
const gameBoard = document.querySelector("#game-board");
const gameControls = document.querySelector("#game-controls");
function fitGameBoard() {
  if (canvas.hidden || gameBoard.clientHeight === 0) return;
  const aspect = canvas.width / canvas.height;
  const controlStyle = getComputedStyle(gameControls);
  const gap = parseFloat(controlStyle.marginTop);
  const wideHeight = gameBoard.clientHeight - parseFloat(controlStyle.minHeight) - gap;
  const wideWidth = Math.min(gameBoard.clientWidth, wideHeight * aspect);
  gameControls.classList.toggle("compact-controls", wideWidth < 480);
  const height = gameBoard.clientHeight - gameControls.getBoundingClientRect().height - gap;
  const width = Math.max(0, Math.floor(Math.min(gameBoard.clientWidth, (height - 2) * aspect + 2)));
  canvas.style.width = `${width}px`;
  gameControls.style.width = `${width}px`;
}
const gameBoardObserver = new ResizeObserver(fitGameBoard);
gameBoardObserver.observe(gameBoard);
gameBoardObserver.observe(gameControls);
const locationDialog = document.querySelector("#solo-location");
const armoryPanel = document.querySelector("#armory");
const armoryCategory = document.querySelector("#armory-category");
const locationEntry = document.querySelector("#location-entry");
const enterLocation = document.querySelector("#enter-location");
let soloLocationTransition = "idle";
let soloLocationReturnContext = null;
const saveKey = "quest-solo-save-v1";
let lastSave = null;
let savingEnabled = true;

function saveError(message) {
  savingEnabled = false;
  document.querySelector("#save-status").textContent = message;
  document.querySelector("#battle-save-status").textContent = message;
}

async function loadMonsterGallery() {
  const status = document.querySelector("#monster-gallery-status");
  const grid = document.querySelector("#monster-gallery-grid");
  try {
    const response = await fetch("./game-assets/monsters/manifest.json");
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const manifest = await response.json();
    if (!Array.isArray(manifest.portraits) || manifest.portraits.length !== 144) {
      throw new Error("Unsupported portrait catalog");
    }
    let currentLevel = null;
    let levelGrid = null;
    for (const portrait of manifest.portraits) {
      if (!Number.isInteger(portrait.level) || portrait.level < 1 || portrait.level > 8 ||
          typeof portrait.name !== "string" || typeof portrait.src !== "string" ||
          !/^\.\/game-assets\/monsters\/level[1-8]\/[^/]+\.jpg$/.test(portrait.src)) {
        throw new Error("Invalid portrait entry");
      }
      if (portrait.level !== currentLevel) {
        currentLevel = portrait.level;
        const group = document.createElement("section");
        group.className = "monster-gallery-level";
        const heading = document.createElement("h3");
        heading.textContent = `Level ${currentLevel}`;
        group.append(heading);
        levelGrid = document.createElement("div");
        levelGrid.className = "monster-gallery-grid";
        group.append(levelGrid);
        grid.append(group);
      }
      const figure = document.createElement("figure");
      const image = document.createElement("img");
      image.src = portrait.src;
      image.alt = `${portrait.name} portrait`;
      image.loading = "lazy";
      const caption = document.createElement("figcaption");
      caption.textContent = `Level ${portrait.level}: ${portrait.name}`;
      figure.append(image, caption);
      levelGrid.append(figure);
    }
    status.textContent = `${manifest.portraits.length} monster portraits available.`;
  } catch (error) {
    status.textContent = "Monster portraits are unavailable; solo gameplay can continue.";
  }
}

async function loadClientArtworkGallery() {
  const status = document.querySelector("#client-art-gallery-status");
  const grid = document.querySelector("#client-art-gallery-grid");
  try {
    const response = await fetch("./game-assets/client-art/manifest.json");
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const manifest = await response.json();
    if (!Array.isArray(manifest.artwork) || manifest.artwork.length !== 20) {
      throw new Error("Unsupported artwork catalog");
    }
    for (const artwork of manifest.artwork) {
      if (typeof artwork.name !== "string" || typeof artwork.src !== "string" ||
          !/^\.\/game-assets\/client-art\/[A-Za-z0-9_-]+\.(?:jpg|bmp)$/.test(artwork.src)) {
        throw new Error("Invalid artwork entry");
      }
      const figure = document.createElement("figure");
      const image = document.createElement("img");
      image.src = artwork.src;
      image.alt = `${artwork.name} artwork`;
      image.loading = "lazy";
      const caption = document.createElement("figcaption");
      caption.textContent = artwork.name;
      figure.append(image, caption);
      grid.append(figure);
    }
    status.textContent = `${manifest.artwork.length} additional client images available.`;
  } catch (error) {
    status.textContent = "Other client artwork is unavailable; solo gameplay can continue.";
  }
}

async function loadRemainingClientResources() {
  const status = document.querySelector("#client-resources-status");
  const bitmapGrid = document.querySelector("#client-resources-grid");
  const mapList = document.querySelector("#client-map-files");
  const musicList = document.querySelector("#client-music-files");
  try {
    const [bitmapResponse, mapResponse, musicResponse] = await Promise.all([
      fetch("./game-assets/client-resources/bitmaps.json"),
      fetch("./game-assets/maps/manifest.json"),
      fetch("./game-assets/music/manifest.json"),
    ]);
    if (!bitmapResponse.ok || !mapResponse.ok || !musicResponse.ok) {
      throw new Error("A client asset catalog is unavailable");
    }
    const [bitmapCatalog, mapCatalog, musicCatalog] = await Promise.all([
      bitmapResponse.json(), mapResponse.json(), musicResponse.json(),
    ]);
    if (!Array.isArray(bitmapCatalog.bitmaps) || bitmapCatalog.bitmaps.length !== 238 ||
        !Array.isArray(mapCatalog.maps) || mapCatalog.maps.length !== 5 ||
        !Array.isArray(musicCatalog.tracks) || musicCatalog.tracks.length !== 8) {
      throw new Error("Unsupported client asset catalog");
    }
    for (const bitmap of bitmapCatalog.bitmaps) {
      if (!Number.isSafeInteger(bitmap.id) || bitmap.id === 264 ||
          !Number.isSafeInteger(bitmap.width) || !Number.isSafeInteger(bitmap.height) ||
          ![4, 8, 24].includes(bitmap.bitsPerPixel) ||
          bitmap.src !== `./game-assets/client-resources/bitmaps/resource-${bitmap.id}.bmp`) {
        throw new Error("Invalid embedded bitmap entry");
      }
      const figure = document.createElement("figure");
      const image = document.createElement("img");
      image.src = bitmap.src;
      image.alt = `Embedded client bitmap resource ${bitmap.id}`;
      image.loading = "lazy";
      const caption = document.createElement("figcaption");
      caption.textContent = `Resource ${bitmap.id} · ${bitmap.width} × ${bitmap.height} · ${bitmap.bitsPerPixel}-bit`;
      figure.append(image, caption);
      bitmapGrid.append(figure);
    }
    for (const map of mapCatalog.maps) {
      if (typeof map.name !== "string" || typeof map.file !== "string" ||
          !["standard2", "dungeon"].includes(map.tileset) ||
          !/^\.\/game-assets\/maps\/[A-Za-z0-9_-]+\.qmp$/.test(map.src) ||
          map.src !== `./game-assets/maps/${map.file}`) {
        throw new Error("Invalid map entry");
      }
      const item = document.createElement("li");
      const link = document.createElement("a");
      link.href = map.src;
      link.download = map.file;
      link.textContent = `${map.name} (${map.width} × ${map.height}, ${map.tileset}) — download`;
      item.append(link);
      mapList.append(item);
    }
    for (const track of musicCatalog.tracks) {
      if (typeof track.name !== "string" || typeof track.file !== "string" ||
          !/^\.\/game-assets\/music\/[A-Za-z0-9_-]+\.mid$/.test(track.src) ||
          track.src !== `./game-assets/music/${track.file}`) {
        throw new Error("Invalid MIDI entry");
      }
      const item = document.createElement("li");
      const link = document.createElement("a");
      link.href = track.src;
      link.download = track.file;
      link.textContent = `${track.name} — download MIDI`;
      item.append(link);
      musicList.append(item);
    }
    status.textContent = "238 embedded bitmaps, 5 map files and 8 MIDI tracks available.";
  } catch (error) {
    status.textContent = "Some embedded client resources are unavailable; solo gameplay can continue.";
  }
}

function saveSolo() {
  if (!savingEnabled || !soloCharacter || !playerHealth) return;
  const phases = ["active", "enemy-turn", "victory", "defeat", "allocating"];
  const battle = phases.includes(battlePhase) ? {
    phase: battlePhase, health: monsterHealth, state: soloBattle,
    log: [...battleLog.children].map((line) => line.textContent),
  } : null;
  const snapshot = JSON.stringify({
    version: 1, nickname, character: soloCharacter, health: playerHealth,
    position: { x: mapX, y: mapY }, battle,
  });
  try {
    if (localStorage.getItem(saveKey) !== lastSave) {
      saveError("Saving stopped: this game's save changed in another tab. Reload to see the saved version.");
      return;
    }
    localStorage.setItem(saveKey, snapshot);
    lastSave = snapshot;
  } catch (error) {
    saveError("Could not save progress in this browser. Current changes may be lost on reload.");
  }
}

function readSoloSave() {
  try {
    lastSave = localStorage.getItem(saveKey);
    if (lastSave === null) return null;
    const saved = JSON.parse(lastSave);
    const integer = (value, min = 0) => Number.isSafeInteger(value) && value >= min;
    const skill = (value, min = 0) => Number.isFinite(value) && value >= min;
    const health = (value, min) => value && integer(value.max, 1) &&
      integer(value.current, min) && value.current <= value.max;
    const c = saved.character;
    const b = saved.battle;
    const skillProgressValid = !Object.hasOwn(c || {}, "skillProgress") ||
      (c.skillProgress && !Array.isArray(c.skillProgress) &&
       Object.keys(c.skillProgress).length === Object.keys(SOLO_SKILL_NAMES).length &&
       Object.keys(SOLO_SKILL_NAMES).every((key) => integer(c.skillProgress[key])));
    if (saved.version !== 1 || typeof saved.nickname !== "string" ||
        !/^[A-Za-z0-9 _-]{3,20}$/.test(saved.nickname) ||
        !c || c.id !== SOLO_CHARACTER_RECORD.id ||
        !["level", "strength", "defense", "dexterity", "intelligence"]
          .every((key) => integer(c[key], 1)) ||
        !skill(c.unarmed, 1) || !skill(c.dodge) || !skill(c.parry) ||
        !["experience", "gold", "points"].every((key) => integer(c[key])) ||
        !skillProgressValid ||
        !health(c.mana, 0) || !health(saved.health, 0) ||
        !Array.isArray(c.allocations) || c.allocations.length !== 6 ||
        !c.allocations.every((value) => integer(value) && value <= 3) || c.points > 5 ||
        !saved.position || !integer(saved.position.x) || !integer(saved.position.y) ||
        (b !== null && (!b || !["active", "enemy-turn", "victory", "defeat", "allocating"].includes(b.phase) ||
          !health(b.health, 0) || !b.state || b.state.enemy?.id !== SUPPORTED_SOLO_ENEMIES.slime.id ||
          b.health.max !== SUPPORTED_SOLO_ENEMIES.slime.hp ||
          b.state.power !== SUPPORTED_SOLO_ENEMIES.slime.power ||
          !integer(b.state.fleeAttempts) || b.state.fleeAttempts > 2 ||
          typeof b.state.completed !== "boolean" ||
          !Number.isFinite(b.state.playerGauge) || !Number.isFinite(b.state.enemyGauge) ||
          (b.state.effectCounters !== undefined &&
            (!b.state.effectCounters ||
             !["attackRecordDelay", "secondaryDelay"].every((key) =>
               Number.isInteger(b.state.effectCounters[key]) &&
               b.state.effectCounters[key] >= -32768 && b.state.effectCounters[key] <= 32767))) ||
          !Array.isArray(b.log) || b.log.length > 60 || !b.log.every((line) => typeof line === "string") ||
          (["victory", "defeat", "allocating"].includes(b.phase) !== b.state.completed) ||
          (["active", "enemy-turn"].includes(b.phase) && (saved.health.current === 0 || b.health.current === 0)) ||
          (["victory", "allocating"].includes(b.phase) && b.health.current !== 0) ||
          (b.phase === "defeat" && saved.health.current !== 0) ||
          (b.phase === "allocating" && c.points + c.allocations.reduce((a, v) => a + v, 0) !== 5)))) {
      throw new Error("Unsupported save.");
    }
    return saved;
  } catch (error) {
    saveError("Could not read the solo save. It may be damaged, incompatible, or browser storage may be unavailable; it has not been replaced.");
    document.querySelector("#solo-play button").disabled = true;
    document.querySelector("#reset-save-home").hidden = false;
    return null;
  }
}

function openResetSaveDialog() {
  document.querySelector("#reset-save-dialog").showModal();
}

function resetSoloSave() {
  try {
    localStorage.removeItem(saveKey);
  } catch (error) {
    saveError("Could not reset the solo save. The browser did not remove the saved data.");
    document.querySelector("#reset-save-dialog").close();
    return;
  }
  lastSave = null;
  savingEnabled = true;
  document.querySelector("#reset-save-home").hidden = true;
  document.querySelector("#reset-save-dialog").close();
  location.reload();
}

window.addEventListener("storage", (event) => {
  if (event.key === saveKey || event.key === null) {
    if (event.newValue !== lastSave) {
      saveError("Saving stopped: this game's save changed in another tab. Reload to see the saved version.");
    }
  }
});

function randomInteger(minimum, maximum) {
  return Math.floor(Math.random() * (maximum - minimum + 1)) + minimum;
}

function roundEven(value) {
  const lower = Math.floor(value);
  const fraction = value - lower;
  if (fraction === 0.5) return lower % 2 === 0 ? lower : lower + 1;
  return fraction < 0.5 ? lower : lower + 1;
}

function skillProgressThreshold(skillValue) {
  const value = Math.fround(skillValue);
  return (value + 3) ** 2 * (value + 2);
}

function createSkillProgress() {
  return { unarmed: 0, dodge: 0, parry: 0 };
}

function awardSkillProgress(character, skill, points) {
  if (!character || !Object.hasOwn(SOLO_SKILL_NAMES, skill)) {
    throw new TypeError("Unsupported solo skill.");
  }
  if (!Number.isSafeInteger(points)) {
    throw new TypeError("Skill progress points must be an integer.");
  }
  if (!character.skillProgress ||
      !Number.isSafeInteger(character.skillProgress[skill]) ||
      character.skillProgress[skill] < 0 ||
      !Number.isFinite(character[skill]) || character[skill] < 0) {
    throw new RangeError("Invalid solo skill state.");
  }
  if (points <= 0) points = 1;
  const progress = character.skillProgress[skill] + points;
  if (!Number.isSafeInteger(progress)) {
    throw new RangeError("Solo skill progress is outside the supported range.");
  }
  const threshold = skillProgressThreshold(character[skill]);
  if (!Number.isFinite(threshold)) {
    throw new RangeError("Solo skill threshold is outside the supported range.");
  }
  character.skillProgress[skill] = progress;
  if (progress < threshold) return null;

  const increment = Math.fround(Math.fround(character[skill]) + Math.fround(0.2));
  character[skill] = Math.fround(roundEven(increment * 10) / 10);
  return character[skill];
}

function awardSoloSkillProgress(skill, points) {
  const increasedTo = awardSkillProgress(soloCharacter, skill, points);
  if (increasedTo !== null) {
    addBattleLog(`${SOLO_SKILL_NAMES[skill]} skill increased to ${increasedTo.toFixed(1)}.`);
  }
}

function experienceThreshold(level) {
  return 2 * level * (level + 3) ** 2;
}

function dexterityRatio() {
  const value = ((soloCharacter.dexterity + 1) / (soloCharacter.level * 0.85)) ** 0.6;
  return Math.max(0, Math.min(2, Math.fround(roundEven(value * 1000) / 1000)));
}

function createSoloCharacter(nickname) {
  const record = SOLO_CHARACTER_RECORD;
  if (!nickname || record.hp < 1 || record.maxHp < record.hp ||
      record.mp < 0 || record.maxMp < record.mp) {
    throw new Error("Unsupported solo character record.");
  }
  return {
    id: record.id,
    level: record.level,
    experience: 0,
    gold: 0,
    strength: record.strength,
    defense: record.defense,
    dexterity: record.dexterity,
    intelligence: record.intelligence,
    mana: { max: record.maxMp, current: record.mp },
    unarmed: record.unarmed,
    dodge: record.dodge,
    parry: record.parry,
    skillProgress: createSkillProgress(),
    allocations: [0, 0, 0, 0, 0, 0],
    points: 0,
  };
}

function selectSoloEncounter(character, terrainEligible) {
  if (!character || character.id !== SOLO_CHARACTER_RECORD.id || !terrainEligible) return null;
  const enemy = SUPPORTED_SOLO_ENEMIES.slime;
  if (!enemy || !Number.isSafeInteger(enemy.hp) || enemy.hp < 1 ||
      !Number.isSafeInteger(enemy.power) || enemy.power < 0) return null;
  return enemy;
}

function soloEnemyName() {
  return soloBattle?.enemy?.name || "Unknown enemy";
}

function soloAttackDamage() {
  const power = 2.25 * soloCharacter.dexterity + 1.75 * soloCharacter.strength;
  let damage = Math.floor(
    Math.min(playerHealth.current, playerHealth.max) / playerHealth.max * power);
  if (damage === 0) damage = 1;
  if (soloCharacter.level > 3 * soloCharacter.unarmed &&
      randomInteger(1, roundEven(0.75 * soloCharacter.level)) > 3 * soloCharacter.unarmed) {
    damage = 0;
  }
  return damage;
}

function soloEnemyDamage() {
  const mitigation = Math.min(soloCharacter.defense / 3, 95);
  let damage = Math.max(1, roundEven(
    monsterHealth.current / monsterHealth.max * soloBattle.power * (1 - mitigation / 100)));
  if (randomInteger(1, 9) === 1) {
    damage = 0;
    awardSoloSkillProgress("dodge", 5);
    awardSoloSkillProgress("parry", 5);
  }
  const ratio = dexterityRatio();
  const roll = randomInteger(roundEven(-ratio * 10), roundEven(Math.abs(2.5 - ratio) * 1000));
  const defense = randomInteger(1, 3);
  if (defense === 1 && roll < soloCharacter.dodge) {
    damage = 0;
    awardSoloSkillProgress("dodge", Math.trunc((soloCharacter.level + 120) / 20));
    addBattleLog(`You dodge the ${soloEnemyName()}'s attack.`);
  } else if (defense !== 1 && roll < soloCharacter.parry) {
    damage = roundEven(damage * 0.25);
    awardSoloSkillProgress("parry", Math.trunc((soloCharacter.level + 120) / 40));
    addBattleLog(`You parry the ${soloEnemyName()}'s attack.`);
  }
  return damage;
}

function encountersReady() {
  return playMode === "solo";
}

function drawCharacter(target, x, y, scale = 1, direction = spriteDirection, frame = spriteFrame) {
  target.imageSmoothingEnabled = false;
  if (sprites && spriteNumber >= 1 && spriteNumber <= sprites.width / 72) {
    target.drawImage(sprites, (spriteNumber - 1) * 72 + frame * 24, direction * 32,
      24, 32, x + 4 * scale, y, 24 * scale, 32 * scale);
  } else {
    target.fillStyle = "#ffdc67";
    target.strokeStyle = "#24200d";
    target.lineWidth = 2 * scale;
    target.beginPath();
    target.arc(x + 16 * scale, y + 16 * scale, 7 * scale, 0, Math.PI * 2);
    target.fill();
    target.stroke();
  }
}
function drawBattleCharacter() {
  const portrait = document.querySelector("#battle-player-sprite");
  const target = portrait.getContext("2d");
  target.clearRect(0, 0, portrait.width, portrait.height);
  drawCharacter(target, -16, 0, 4, 1, 1);
}

function drawMap() {
  const columns = canvas.width / tileSize;
  const rows = canvas.height / tileSize;
  const left = Math.floor(viewX) - playerColumn;
  const top = Math.floor(viewY) - playerRow;
  const offsetX = Math.round((viewX - Math.floor(viewX)) * tileSize);
  const offsetY = Math.round((viewY - Math.floor(viewY)) * tileSize);
  const sheetColumns = mapImage.width / tileSize;
  context.clearRect(0, 0, canvas.width, canvas.height);
  context.imageSmoothingEnabled = false;
  for (let y = 0; y <= rows; y++) {
    for (let x = 0; x <= columns; x++) {
      const worldX = left + x;
      const worldY = top + y;
      if (worldX < 0 || worldY < 0 || worldX >= worldMap.width || worldY >= worldMap.height) continue;
      const tile = worldMap.tiles[worldY * worldMap.width + worldX];
      if (tile === 0) continue;
      const index = tile - 1;
      context.drawImage(mapImage, (index % sheetColumns) * tileSize, Math.floor(index / sheetColumns) * tileSize,
        tileSize, tileSize, x * tileSize - offsetX, y * tileSize - offsetY, tileSize, tileSize);
    }
  }
  const centerX = playerColumn * tileSize;
  const centerY = playerRow * tileSize;
  drawCharacter(context, centerX, centerY);
}

function startStep(direction) {
  const [dx, dy] = directions[direction];
  spriteDirection = dy < 0 ? 0 : dx > 0 ? 1 : dy > 0 ? 2 : 3;
  const targetX = Math.max(0, Math.min(worldMap.width - 1, mapX + dx));
  const targetY = Math.max(0, Math.min(worldMap.height - 1, mapY + dy));
  if ((targetX === mapX && targetY === mapY) ||
      blockedTiles.has(worldMap.tiles[targetY * worldMap.width + targetX])) {
    queuedDirection = null;
    spriteFrame = 1;
    drawMap();
    updateEncounterButton();
    return;
  }
  walking = { fromX: mapX, fromY: mapY, targetX, targetY, started: null };
  updateEncounterButton();
  requestAnimationFrame(animateStep);
}

function animateStep(timestamp) {
  if (walking.started === null) walking.started = timestamp;
  const progress = Math.min((timestamp - walking.started) / stepDuration, 1);
  const visualProgress = reducedMotion.matches && progress < 1 ? 0 : progress;
  viewX = walking.fromX + (walking.targetX - walking.fromX) * visualProgress;
  viewY = walking.fromY + (walking.targetY - walking.fromY) * visualProgress;
  spriteFrame = reducedMotion.matches ? 1 : Math.min(Math.floor(progress * 3), 2);
  if (progress === 1) {
    mapX = walking.targetX;
    mapY = walking.targetY;
    walking = null;
    spriteFrame = 1;
    saveSolo();
    drawMap();
    if (currentSoloLocation()?.automatic && openSoloLocation()) return;
    if (battlePhase === "idle" && encounterAvailable && playerHealth &&
        encountersReady() &&
        (playMode === "solo" ? soloEncounterTerrainReady() :
          grassTiles.has(worldMap.tiles[mapY * worldMap.width + mapX])) &&
        Math.random() < (playMode === "solo" ? soloEncounterChance : grassEncounterChance)) {
      requestEncounter();
    }
    const next = [...heldDirections].at(-1) || queuedDirection;
    queuedDirection = null;
    if (next && battlePhase === "idle") startStep(next);
    else updateEncounterButton();
  } else {
    drawMap();
    requestAnimationFrame(animateStep);
  }
}

function requestStep(direction) {
  if (!worldMap || document.querySelector("#world").hidden || battlePhase !== "idle" ||
      locationDialog.open) return;
  if (walking) queuedDirection = direction;
  else startStep(direction);
}

function clearMovementInput() {
  heldDirections.clear();
  queuedDirection = null;
}

async function loadSprites() {
  const message = document.querySelector("#sprite-status");
  try {
    const image = new Image();
    image.src = "./game-assets/sprites.bmp";
    await image.decode();
    if (image.width !== 3168 || image.height !== 256) throw new Error("Unsupported sprite sheet dimensions.");
    const sheet = document.createElement("canvas");
    sheet.width = image.width;
    sheet.height = image.height;
    const sheetContext = sheet.getContext("2d", { willReadFrequently: true });
    sheetContext.drawImage(image, 0, 0);
    const pixels = sheetContext.getImageData(0, 0, sheet.width, sheet.height);
    const key = pixels.data.slice(0, 3);
    for (let i = 0; i < pixels.data.length; i += 4) {
      if (pixels.data[i] === key[0] && pixels.data[i + 1] === key[1] && pixels.data[i + 2] === key[2]) {
        pixels.data[i + 3] = 0;
      }
    }
    sheetContext.putImageData(pixels, 0, 0);
    sprites = sheet;
    if (spriteNumber) message.textContent = "";
    if (worldMap) drawMap();
    drawBattleCharacter();
  } catch (error) {
    message.textContent = "Character artwork is unavailable; using a dot. Include sprites.bmp in the static package, or check the gateway's installed client.exe.";
  }
}

async function loadMap() {
  try {
    const response = await fetch("./game-assets/llirrem.qmp");
    if (!response.ok) throw new Error("Map unavailable. Include game-assets in the static package, or start the gateway with --assets-dir.");
    const bytes = new Uint8Array(await response.arrayBuffer());
    if (!bytes.length) throw new Error("The Quest map is empty.");
    const view = new DataView(bytes.buffer);
    const header = 1 + bytes[0] * 2;
    if (header + 4 > bytes.length) throw new Error("The Quest map header is incomplete.");
    const sheet = new TextDecoder("utf-16le", { fatal: true }).decode(bytes.slice(1, header));
    if (sheet.toLowerCase() !== "standard2") throw new Error("This map requires a different tilesheet.");
    const width = view.getUint16(header, true);
    const height = view.getUint16(header + 2, true);
    const records = header + 4;
    if (!width || !height || width * height > 100000 || records + width * height * 3 > bytes.length) {
      throw new Error("The Quest map has an unsupported layout.");
    }
    const tiles = new Uint16Array(width * height);
    for (let i = 0; i < tiles.length; i++) {
      const offset = records + i * 3;
      if (bytes[offset + 2] !== 0) throw new Error("The Quest map contains an unsupported tile record.");
      // The supplied town view matches a 255-step extension, not a 16-bit tile index.
      tiles[i] = bytes[offset] * 255 + bytes[offset + 1];
    }
    const image = new Image();
    image.src = "./game-assets/standard2.bmp";
    await image.decode();
    if (image.width % tileSize || image.height % tileSize ||
        tiles.some((tile) => tile > (image.width / tileSize) * (image.height / tileSize))) {
      throw new Error("The Quest tilesheet does not match the map.");
    }
    worldMap = { width, height, tiles };
    mapImage = image;
    mapX = Math.min(98, width - 1);
    mapY = Math.min(101, height - 1);
    viewX = mapX;
    viewY = mapY;
    canvas.hidden = false;
    document.querySelector("#map-controls").hidden = false;
    drawMap();
    updateEncounterButton();
    return true;
  } catch (error) {
    mapLoadError = `Could not load Llirrem: ${error.message}`;
    return false;
  }
}

document.querySelector("#map-error").addEventListener("close", () => {
  const form = document.querySelector("#solo-play");
  (form.querySelector("button").disabled ? form.elements.nickname : form.querySelector("button")).focus();
});

async function startSolo(saved = null) {
  if (playMode !== null) return;
  const form = document.querySelector("#solo-play");
  if (location.protocol !== "http:" && location.protocol !== "https:") {
    status.textContent = "Solo play needs static HTTP hosting to load the bundled assets. It does not need a Quest server or gateway.";
    return;
  }
  const name = saved ? saved.nickname : form.elements.nickname.value.trim();
  if (!/^[A-Za-z0-9 _-]{3,20}$/.test(name)) {
    status.textContent = "Use a character name with 3-20 letters, digits, spaces, underscores or hyphens.";
    return;
  }
  playMode = "solo";
  form.querySelector("button").disabled = true;
  if (!await loadMap()) {
    status.textContent = "";
    playMode = null;
    form.querySelector("button").disabled = !!saved;
    document.querySelector("#map-error-message").textContent = mapLoadError;
    document.querySelector("#map-error").showModal();
    return;
  }
  if (saved && (saved.position.x >= worldMap.width || saved.position.y >= worldMap.height)) {
    saveError("The saved position is not valid for this map. The save has not been replaced.");
    playMode = null;
    return;
  }
  nickname = name;
  spriteNumber = 1;
  await loadSprites();
  playerHealth = saved ? saved.health : { max: SOLO_CHARACTER_RECORD.maxHp, current: SOLO_CHARACTER_RECORD.hp };
  soloCharacter = saved ? saved.character : createSoloCharacter(name);
  if (!soloCharacter.skillProgress) soloCharacter.skillProgress = createSkillProgress();
  if (saved) {
    mapX = viewX = saved.position.x;
    mapY = viewY = saved.position.y;
    drawMap();
  }
  updateHealth();
  document.querySelector("#character").textContent = nickname;
  document.querySelector("#play-modes").hidden = true;
  document.querySelector("#world").hidden = false;
  updateEncounterButton();
  if (saved?.battle) restoreBattle(saved.battle);
  saveSolo();
  canvas.focus();
}

document.querySelector("#solo-play").addEventListener("submit", (event) => {
  event.preventDefault();
  void startSolo();
});

document.querySelector("#forum-archive").addEventListener("click", () => {
  window.open("/forum/", "_blank", "noopener,noreferrer");
});

function setupInfoPopup(id) {
  const control = document.querySelector(`#${id}-control`);
  const button = document.querySelector(`#${id}`);
  const panel = document.querySelector(`#${id}-panel`);
  let pinned = false;
  let hovered = false;

  function positionPanel() {
    if (panel.hidden) return;
    const rect = button.getBoundingClientRect();
    const margin = 8;
    const above = Math.max(0, Math.min(window.innerHeight, rect.top) - margin);
    const below = Math.max(0, window.innerHeight - Math.max(0, rect.bottom) - margin);
    const placeBelow = below >= above;
    panel.style.maxHeight = `${Math.min(window.innerHeight * 0.6, placeBelow ? below : above)}px`;
    panel.style.top = placeBelow ? `${Math.max(0, rect.bottom)}px` : "auto";
    panel.style.bottom = placeBelow ? "auto" : `${Math.max(0, window.innerHeight - rect.top)}px`;
    const width = panel.getBoundingClientRect().width;
    const left = id === "about" ? rect.left :
      id === "assets" ? (rect.left + rect.right - width) / 2 : rect.right - width;
    panel.style.left = `${Math.max(0, Math.min(left, window.innerWidth - width))}px`;
  }

  function show() {
    panel.hidden = false;
    positionPanel();
    button.setAttribute("aria-expanded", "true");
  }

  function hide() {
    pinned = false;
    panel.hidden = true;
    button.setAttribute("aria-expanded", "false");
    if (panel.contains(document.activeElement)) button.focus();
  }

  control.addEventListener("pointerenter", (event) => {
    if (event.pointerType !== "mouse") return;
    hovered = true;
    show();
  });
  control.addEventListener("pointerleave", () => {
    hovered = false;
    if (!pinned && !panel.contains(document.activeElement)) hide();
  });
  button.addEventListener("click", () => {
    if (pinned) {
      hide();
    } else {
      pinned = true;
      show();
    }
  });
  control.addEventListener("focusout", (event) => {
    if (!pinned && !hovered && !control.contains(event.relatedTarget)) hide();
  });
  document.querySelector(`#close-${id}`).addEventListener("click", hide);
  document.addEventListener("click", (event) => {
    if (!control.contains(event.target)) hide();
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !panel.hidden) {
      event.preventDefault();
      hide();
    }
  });
  window.addEventListener("resize", positionPanel);
  window.addEventListener("scroll", positionPanel);
}

setupInfoPopup("about");
setupInfoPopup("assets");
setupInfoPopup("attribution");

const directions = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
document.querySelector("#map-controls").addEventListener("click", (event) => {
  const direction = event.target.closest("button")?.dataset.direction;
  if (directions[direction]) requestStep(direction);
});
const arrowDirections = { ArrowUp: "up", ArrowDown: "down", ArrowLeft: "left", ArrowRight: "right" };
document.addEventListener("keydown", (event) => {
  if (!worldMap || document.querySelector("#world").hidden || battlePhase !== "idle" ||
      locationDialog.open ||
      event.altKey || event.ctrlKey || event.metaKey ||
      (event.target instanceof Element &&
       (event.target.closest("input, textarea, select") || event.target.isContentEditable))) return;
  const direction = arrowDirections[event.key];
  if (direction) {
    event.preventDefault();
    if (event.repeat && !heldDirections.has(direction)) return;
    if (!heldDirections.has(direction)) {
      heldDirections.add(direction);
      requestStep(direction);
    }
  }
});
document.addEventListener("keyup", (event) => {
  const direction = arrowDirections[event.key];
  if (direction) heldDirections.delete(direction);
});
document.addEventListener("focusin", (event) => {
  if (event.target instanceof Element &&
      (event.target.closest("input, textarea, select") || event.target.isContentEditable)) {
    clearMovementInput();
  }
});
window.addEventListener("blur", clearMovementInput);
document.addEventListener("visibilitychange", () => {
  if (document.hidden) clearMovementInput();
});

const battleDialog = document.querySelector("#encounter");
const battleMessage = document.querySelector("#battle-message");
const attack = document.querySelector("#attack");
const flee = document.querySelector("#flee");
const leaveEncounter = document.querySelector("#leave-encounter");
const battleLog = document.querySelector("#battle-log");
const allocationForm = document.querySelector("#stat-allocation");
const allocationNames = ["Maximum HP", "STR", "DEF", "DEX", "INT", "Maximum MP"];

function updateAllocation() {
  document.querySelector("#allocation-points").textContent = `${soloCharacter.points} points remaining. Allocate all five; at most three per stat.`;
  for (const [index, row] of [...allocationForm.querySelectorAll("[data-stat]")].entries()) {
    row.querySelector("output").textContent = soloCharacter.allocations[index];
    row.querySelector("[data-change='1']").disabled = soloCharacter.points === 0 ||
      soloCharacter.allocations[index] >= 3;
    row.querySelector("[data-change='-1']").disabled = soloCharacter.allocations[index] === 0;
  }
  allocationForm.querySelector("[type='submit']").disabled = soloCharacter.points !== 0;
}

allocationForm.addEventListener("click", (event) => {
  if (battlePhase !== "allocating") return;
  const button = event.target.closest("button[data-change]");
  if (!button || button.disabled) return;
  const index = Number(button.closest("[data-stat]").dataset.stat);
  const change = Number(button.dataset.change);
  const value = soloCharacter.allocations[index] + change;
  if (value < 0 || value > 3 || soloCharacter.points - change < 0) return;
  soloCharacter.allocations[index] = value;
  soloCharacter.points -= change;
  updateAllocation();
  saveSolo();
});

allocationForm.addEventListener("submit", (event) => {
  event.preventDefault();
  if (battlePhase !== "allocating" || soloCharacter.points !== 0 ||
      soloCharacter.allocations.reduce((sum, value) => sum + value, 0) !== 5) return;
  const [hp, strength, defense, dexterity, intelligence, mana] = soloCharacter.allocations;
  playerHealth.max += hp;
  soloCharacter.strength += strength;
  soloCharacter.defense += defense;
  soloCharacter.dexterity += dexterity;
  soloCharacter.intelligence += intelligence;
  soloCharacter.mana.max += mana;
  addBattleLog(`Allocated: ${soloCharacter.allocations.map((value, index) =>
    `${allocationNames[index]} +${value}`).join(", ")}. Current HP and MP are unchanged.`);
  allocationForm.hidden = true;
  battlePhase = "victory";
  battleMessage.textContent = "Level-up points applied. Leave the area to continue exploring.";
  leaveEncounter.hidden = false;
  updateHealth();
  saveSolo();
  leaveEncounter.focus();
});

function addBattleLog(message) {
  const line = document.createElement("p");
  line.textContent = message;
  battleLog.append(line);
  while (battleLog.children.length > 60) battleLog.firstElementChild.remove();
  battleLog.scrollTop = battleLog.scrollHeight;
}

function showBattleHit(selector) {
  const combatant = document.querySelector(selector);
  combatant.classList.remove("battle-hit");
  void combatant.offsetWidth;
  combatant.classList.add("battle-hit");
}

function updateHealth() {
  const statGroups = document.querySelectorAll("#stats .stat-group");
  const statsFallback = document.querySelector("#stats-fallback");
  for (const group of statGroups) group.hidden = !soloCharacter;
  statsFallback.hidden = Boolean(soloCharacter);
  if (!soloCharacter) {
    statsFallback.textContent = `HP: ${playerHealth.current} / ${playerHealth.max} (local prototype)`;
  } else {
    document.querySelector("#stat-level").textContent = soloCharacter.level;
    document.querySelector("#stat-hp-value").textContent =
      `${playerHealth.current} / ${playerHealth.max}`;
    const hpBar = document.querySelector("#stat-hp-bar");
    hpBar.max = playerHealth.max;
    hpBar.value = playerHealth.current;
    document.querySelector("#stat-mp-value").textContent =
      `${soloCharacter.mana.current} / ${soloCharacter.mana.max}`;
    const mpBar = document.querySelector("#stat-mp-bar");
    mpBar.max = soloCharacter.mana.max;
    mpBar.value = soloCharacter.mana.current;
    document.querySelector("#stat-xp").textContent =
      `${soloCharacter.experience} / ${experienceThreshold(soloCharacter.level)}`;
    document.querySelector("#stat-gold").textContent = soloCharacter.gold;
    document.querySelector("#stat-strength").textContent = soloCharacter.strength;
    document.querySelector("#stat-defense").textContent = soloCharacter.defense;
    document.querySelector("#stat-dexterity").textContent = soloCharacter.dexterity;
    document.querySelector("#stat-intelligence").textContent = soloCharacter.intelligence;
    for (const [key, name] of Object.entries(SOLO_SKILL_NAMES)) {
      const progress = soloCharacter.skillProgress[key];
      const threshold = skillProgressThreshold(soloCharacter[key]);
      document.querySelector(`#skill-${key}-value`).textContent =
        soloCharacter[key].toFixed(1);
      document.querySelector(`#skill-${key}-progress`).textContent =
        `${progress} / ${threshold.toFixed(1)}`;
      const bar = document.querySelector(`#skill-${key}-bar`);
      bar.max = threshold;
      bar.value = progress;
      bar.setAttribute("aria-label", `${name} skill progress`);
    }
  }
  const mana = document.querySelector("#battle-player-mp");
  mana.hidden = !soloCharacter;
  const hp = `HP: ${playerHealth.current} / ${playerHealth.max}`;
  if (soloCharacter) mana.textContent = `MP: ${soloCharacter.mana.current} / ${soloCharacter.mana.max}`;
  document.querySelector("#battle-player-hp").textContent = hp;
  const playerBar = document.querySelector("#battle-player-health");
  playerBar.max = playerHealth.max;
  playerBar.value = playerHealth.current;
  if (monsterHealth) {
    document.querySelector("#monster-hp").textContent = `HP: ${monsterHealth.current} / ${monsterHealth.max}`;
    const monsterBar = document.querySelector("#monster-health");
    monsterBar.max = monsterHealth.max;
    monsterBar.value = monsterHealth.current;
    monsterBar.hidden = false;
  }
}

function soloEncounterTerrainReady() {
  if (!worldMap) return false;
  const tile = worldMap.tiles[mapY * worldMap.width + mapX];
  return soloEncounterTiles.has(tile) && !blockedTiles.has(tile);
}

function currentSoloLocation() {
  if (playMode !== "solo" || !worldMap) return null;
  const tile = worldMap.tiles[mapY * worldMap.width + mapX];
  if (mapX === 101 && mapY === 91 && tile === 23) return soloLocations.chest;
  return soloLocations[soloLocationTiles.get(tile)] || null;
}

function updateArmoryCategory() {
  const category = armoryCategory.selectedOptions[0].textContent;
  document.querySelector("#armory-stock-status").textContent =
    `${category} stock is unavailable: no recovered solo catalog or prices.`;
}

armoryCategory.addEventListener("change", updateArmoryCategory);

function openSoloLocation() {
  const location = currentSoloLocation();
  if (!location || walking || battlePhase !== "idle" || locationDialog.open ||
      document.querySelector("#world").hidden || soloLocationTransition !== "idle") return false;
  clearMovementInput();
  soloLocationTransition = "entering";
  soloLocationReturnContext = {
    x: mapX,
    y: mapY,
    tile: worldMap.tiles[mapY * worldMap.width + mapX],
    nativeExitTarget: location.nativeExitTarget,
  };
  document.querySelector("#location-name").textContent = location.name;
  document.querySelector("#location-description").textContent = location.description;
  document.querySelector("#location-position").textContent =
    location.destinationKind === "unresolved"
      ? `Tile action: ${location.destination}. Browser position: ${mapX}, ${mapY}.`
      : location.nativeExitTarget
        ? `Destination: ${location.destination}. Native exit: ${location.nativeExitTarget.location} (${location.nativeExitTarget.x}, ${location.nativeExitTarget.y}). Browser return mapping unresolved; placeholder: ${mapX}, ${mapY}.`
        : `Destination: ${location.destination}. Native exit target unresolved. Browser return position: ${mapX}, ${mapY}.`;
  document.querySelector("#location-transition").textContent =
    location.destinationKind === "unresolved"
      ? "Native action unavailable: behavior unresolved."
      : "Transition open: movement and encounters are paused.";
  armoryPanel.hidden = location !== soloLocations.armory;
  if (!armoryPanel.hidden) {
    armoryCategory.selectedIndex = 0;
    updateArmoryCategory();
  }
  locationDialog.showModal();
  soloLocationTransition = "open";
  updateEncounterButton();
  document.querySelector("#leave-location").focus();
  return true;
}

function closeSoloLocation() {
  if (!locationDialog.open || soloLocationTransition !== "open") return;
  clearMovementInput();
  soloLocationTransition = "exiting";
  document.querySelector("#location-transition").textContent =
    soloLocationReturnContext
      ? soloLocationReturnContext.nativeExitTarget
        ? `Native exit mapping unresolved. Returning to the browser entrance placeholder ${soloLocationReturnContext.x}, ${soloLocationReturnContext.y}.`
        : `Native exit target unresolved. Returning to the browser entrance position ${soloLocationReturnContext.x}, ${soloLocationReturnContext.y}.`
      : "Returning to the map.";
  locationDialog.close();
}

enterLocation.addEventListener("click", openSoloLocation);
document.querySelector("#leave-location").addEventListener("click", closeSoloLocation);
locationDialog.addEventListener("cancel", (event) => {
  event.preventDefault();
  closeSoloLocation();
});
locationDialog.addEventListener("close", () => {
  clearMovementInput();
  soloLocationTransition = "idle";
  soloLocationReturnContext = null;
  updateEncounterButton();
  canvas.focus();
});

function updateEncounterButton() {
  const location = currentSoloLocation();
  locationEntry.hidden = !location;
  enterLocation.disabled = !!walking || battlePhase !== "idle" || locationDialog.open;
  if (location) enterLocation.textContent = `Open ${location.name}`;
}

function showEncounterError(message) {
  cancelBattleScheduler();
  clearTimeout(encounterTimer);
  encounterTimer = null;
  clearTimeout(battleTurnTimer);
  battleTurnTimer = null;
  encounterAvailable = false;
  battlePhase = "error";
  battleMessage.textContent = message;
  attack.disabled = true;
  flee.disabled = true;
  leaveEncounter.hidden = false;
  leaveEncounter.textContent = "Continue exploring";
  updateEncounterButton();
  leaveEncounter.focus();
}

function requestEncounter() {
  if (battlePhase !== "idle" || walking || !worldMap || !playerHealth || !encounterAvailable ||
      locationDialog.open || !encountersReady() ||
      (playMode === "solo" && !soloEncounterTerrainReady())) return;
  cancelBattleScheduler();
  clearMovementInput();
  battlePhase = "requesting";
  monsterHealth = null;
  document.querySelector("#battle-player-name").textContent = nickname;
  document.querySelector("#monster-name").textContent = playMode === "solo" ? "Unknown enemy" : "Slime";
  document.querySelector("#monster-hp").textContent = "";
  document.querySelector("#monster-health").hidden = true;
  document.querySelector("#monster-image").hidden = true;
  document.querySelector("#battle-player").classList.remove("battle-hit");
  document.querySelector("#battle-monster").classList.remove("battle-hit");
  battleLog.replaceChildren();
  drawBattleCharacter();
  updateHealth();
  attack.disabled = true;
  flee.disabled = true;
  leaveEncounter.hidden = true;
  allocationForm.hidden = true;
  battleMessage.textContent = "Looking for an encounter...";
  updateEncounterButton();
  battleDialog.showModal();
  if (playMode === "solo") {
    const enemy = selectSoloEncounter(soloCharacter, soloEncounterTerrainReady());
    if (!enemy) {
      showEncounterError("No supported enemy is available for this encounter.");
      return;
    }
    document.querySelector("#monster-name").textContent = enemy.name;
    soloCharacter.allocations.fill(0);
    soloCharacter.points = 5;
    soloBattle = {
      enemy,
      power: enemy.power,
      fleeAttempts: 0,
      completed: false,
      playerGauge: 0,
      enemyGauge: 0,
      effectCounters: createBattleEffectCounters(),
    };
    beginEnemyBattle({ current: enemy.hp, max: enemy.hp });
    return;
  }
}

function finishBattle(outcome) {
  cancelBattleScheduler();
  if (soloBattle && playMode === "solo") {
    if (soloBattle.completed) return;
    soloBattle.completed = true;
    soloBattle.effectCounters = createBattleEffectCounters();
    if (outcome === "victory") {
      const reward = Math.max(2, Math.floor((soloBattle.power / 4) ** 0.97 + monsterHealth.max * 0.25));
      const computedGold = Math.floor((Math.trunc(soloBattle.power / 4) + monsterHealth.max * 0.45) ** 0.9);
      const gold = computedGold === 0 ? 1 : computedGold;
      soloCharacter.experience = Math.max(0, Math.floor(soloCharacter.experience + reward));
      soloCharacter.gold += gold;
      addBattleLog(`Victory! Earned ${reward} XP and ${gold} gold.`);
      // The native level check reuses the reward after crediting it.
      if (soloCharacter.experience + reward >= experienceThreshold(soloCharacter.level)) {
        soloCharacter.level += 1;
        soloCharacter.points = 5;
        outcome = "allocating";
        allocationForm.hidden = false;
        updateAllocation();
        addBattleLog(`Reached level ${soloCharacter.level}. Allocate five stat points.`);
      }
    } else {
      soloCharacter.gold = 0;
      soloCharacter.experience = Math.floor(soloCharacter.level <= 50 ?
        soloCharacter.experience * 0.95 :
        soloCharacter.experience - (experienceThreshold(soloCharacter.level) -
          experienceThreshold(soloCharacter.level - 1)));
      addBattleLog("Defeat: all gold lost and the level-dependent XP penalty applied. Level is unchanged.");
    }
    updateHealth();
  }
  battlePhase = outcome;
  battleMessage.textContent = playMode === "solo" ?
    outcome === "defeat" ? "Defeated. Leave the area to restore HP and MP at the provisional starting view." :
      outcome === "allocating" ? "Level increased! Allocate all five points before leaving." :
        `${soloEnemyName()} defeated! XP and gold credited.` :
    outcome === "defeat" ?
    "You were defeated. Return to the starting view to restore your local HP." :
    "You defeated the Slime! No rewards or progress are saved.";
  attack.disabled = true;
  flee.disabled = true;
  leaveEncounter.hidden = outcome === "allocating";
  leaveEncounter.textContent = playMode === "solo" ? "Leave Area" :
    outcome === "defeat" ? "Recover at starting view" : "Continue exploring";
  saveSolo();
  if (outcome === "allocating") allocationForm.querySelector("button:not(:disabled)").focus();
  else leaveEncounter.focus();
}

attack.addEventListener("click", () => {
  if (battlePhase !== "active") return;
  battlePhase = "enemy-turn";
  attack.disabled = true;
  flee.disabled = true;
  const attackDamage = playMode === "solo" ? soloAttackDamage() : 2;
  const damage = Math.min(attackDamage, monsterHealth.current);
  monsterHealth.current = Math.max(0, monsterHealth.current - attackDamage);
  addBattleLog(damage === 0 ? "Your attack missed." : `You hit the ${playMode === "solo" ? soloEnemyName() : "Slime"} for ${damage} HP.`);
  if (damage > 0) showBattleHit("#battle-monster");
  updateHealth();
  if (monsterHealth.current === 0) {
    finishBattle("victory");
    return;
  }
  startEnemyTurn();
});

function cancelBattleScheduler() {
  battleScheduleGeneration += 1;
  battleScheduledActor = null;
  battleSchedulerSuspended = false;
  clearTimeout(battleTurnTimer);
  battleTurnTimer = null;
}

function resolveReadyBattleActor() {
  if (!soloBattle) return null;
  const enemyReady = soloBattle.enemyGauge >= combatGaugeThreshold;
  const playerReady = soloBattle.playerGauge >= combatGaugeThreshold;
  // Recovered native precedence gives enemy readiness priority on a tie.
  if (enemyReady) return "enemy";
  if (playerReady) return "player";
  return null;
}

function initializeBattleScheduler(initialActor) {
  soloBattle.playerGauge = initialActor === "player" ? combatGaugeThreshold : 0;
  soloBattle.enemyGauge = initialActor === "enemy" ? combatGaugeThreshold : 0;
  battleScheduledActor = resolveReadyBattleActor();
}

function startPlayerTurn() {
  battlePhase = "active";
  battleScheduledActor = "player";
  battleMessage.textContent = "Your turn. Attack or flee.";
  attack.disabled = false;
  flee.disabled = false;
  saveSolo();
  attack.focus();
}

function startEnemyTurn() {
  if (battlePhase === "idle" || battlePhase === "defeat" ||
      battlePhase === "victory" || battlePhase === "allocating") return;
  battlePhase = "enemy-turn";
  battleScheduledActor = "enemy";
  if (soloBattle) {
    soloBattle.playerGauge = 0;
    soloBattle.enemyGauge = combatGaugeThreshold;
  }
  attack.disabled = true;
  flee.disabled = true;
  const enemyName = playMode === "solo" ? soloEnemyName() : "Slime";
  battleMessage.textContent = `The ${enemyName} is taking its turn...`;
  saveSolo();
  clearTimeout(battleTurnTimer);
  const scheduleGeneration = ++battleScheduleGeneration;
  battleTurnTimer = setTimeout(() => {
    battleTurnTimer = null;
    if (battlePhase !== "enemy-turn" ||
        battleScheduleGeneration !== scheduleGeneration ||
        battleSchedulerSuspended) return;
    battleScheduledActor = null;
    const damage = playMode === "solo" ? soloEnemyDamage() : 1;
    const inflicted = Math.min(damage, playerHealth.current);
    playerHealth.current = Math.max(0, playerHealth.current - damage);
    addBattleLog(`The ${enemyName} hits you for ${inflicted} HP.`);
    if (damage > 0) showBattleHit("#battle-player");
    updateHealth();
    if (playerHealth.current === 0) {
      cancelBattleScheduler();
      finishBattle("defeat");
    } else {
      if (soloBattle) {
        soloBattle.enemyGauge = 0;
        soloBattle.playerGauge = combatGaugeThreshold;
      }
      const nextActor = resolveReadyBattleActor();
      if (nextActor === "enemy") {
        startEnemyTurn();
      } else {
        startPlayerTurn();
      }
    }
  }, enemyTurnPresentationDelay);
}

function attemptFlee() {
  if (battlePhase !== "active") return;
  soloBattle.fleeAttempts = (soloBattle.fleeAttempts + 1) % 3;
  if (soloCharacter.dexterity > soloCharacter.level || soloBattle.fleeAttempts === 0 ||
      randomInteger(1, 200) <= dexterityRatio() * 100) {
    battlePhase = "fled";
    addBattleLog(`You escaped the ${soloEnemyName()}.`);
    closeEncounter();
  } else {
    addBattleLog(`Escape failed. The ${soloEnemyName()} takes its turn.`);
    startEnemyTurn();
  }
}

function closeEncounter() {
  if (battlePhase === "requesting" || battlePhase === "allocating") return;
  if (playMode === "solo" && battlePhase === "active") {
    attemptFlee();
    return;
  }
  let dismissedEnemyTurn = false;
  if (battlePhase === "enemy-turn") {
    cancelBattleScheduler();
    battlePhase = "fled";
    dismissedEnemyTurn = true;
  } else {
    cancelBattleScheduler();
  }
  if (battlePhase === "defeat") {
    playerHealth.current = playerHealth.max;
    if (soloCharacter) soloCharacter.mana.current = soloCharacter.mana.max;
    mapX = Math.min(98, worldMap.width - 1);
    mapY = Math.min(101, worldMap.height - 1);
    viewX = mapX;
    viewY = mapY;
    updateHealth();
    drawMap();
  }
  battlePhase = "idle";
  if (soloBattle) soloBattle.effectCounters = createBattleEffectCounters();
  saveSolo();
  clearMovementInput();
  battleDialog.close();
  updateEncounterButton();
  canvas.focus();
}

flee.addEventListener("click", closeEncounter);
leaveEncounter.addEventListener("click", closeEncounter);
battleDialog.addEventListener("cancel", (event) => {
  event.preventDefault();
  closeEncounter();
});

document.addEventListener("visibilitychange", () => {
  if (document.hidden) {
    if (battlePhase === "enemy-turn" && battleTurnTimer !== null) {
      clearTimeout(battleTurnTimer);
      battleTurnTimer = null;
      battleScheduleGeneration += 1;
      battleSchedulerSuspended = true;
    }
  } else if (battleSchedulerSuspended && battlePhase === "enemy-turn") {
    battleSchedulerSuspended = false;
    startEnemyTurn();
  }
});

function beginEnemyBattle(health) {
  monsterHealth = health;
  updateHealth();
  const enemyName = playMode === "solo" ? soloEnemyName() : "Slime";
  const image = document.querySelector("#monster-image");
  image.hidden = true;
  image.onload = () => { image.hidden = false; };
  image.src = "./game-assets/slime.jpg";
  battlePhase = "active";
  addBattleLog(`A ${enemyName} appeared!`);
  battleMessage.textContent = "Your turn. Attack or flee.";
  if (playMode === "solo") {
    initializeBattleScheduler("player");
  }
  startPlayerTurn();
  document.querySelector("#battle-rules").textContent = playMode === "solo" ?
    `Recovered HP-scaled Unarmed attacks, enemy mitigation/defenses, conditional escape, rewards and allocation. Starter HP ${SOLO_CHARACTER_RECORD.hp}/${SOLO_CHARACTER_RECORD.maxHp}, MP ${SOLO_CHARACTER_RECORD.mp}/${SOLO_CHARACTER_RECORD.maxMp}, STR/DEF/DEX/INT ${SOLO_CHARACTER_RECORD.strength}/${SOLO_CHARACTER_RECORD.defense}/${SOLO_CHARACTER_RECORD.dexterity}/${SOLO_CHARACTER_RECORD.intelligence}, fixed skills (Unarmed ${SOLO_CHARACTER_RECORD.unarmed}, Dodge/Parry ${SOLO_CHARACTER_RECORD.dodge}/${SOLO_CHARACTER_RECORD.parry}), ${enemyName} HP ${soloBattle.enemy.hp}/power ${soloBattle.enemy.power}, absent equipment. Combat uses a cancelable logical gauge scheduler; native gauge thresholds and elapsed pacing remain unresolved, and the 550ms presentation delay is provisional. Defensive skill progress is recovered, but native starter values, training, weapons, spells, statuses and exact VB6 numeric compatibility are not implemented.` :
    "Prototype battle: attacks deal 2 HP; the Slime takes its turn afterward and hits for 1 HP. HP and results are local and unsaved.";
  if (playMode === "solo") {
    const initiative = randomInteger(2, 4);
    const readiness = randomInteger(4, 9);
    if (soloCharacter.dexterity < soloBattle.power / initiative &&
        dexterityRatio() <= readiness * 0.1) {
      addBattleLog(`The ${enemyName} has the initiative.`);
      startEnemyTurn();
    }
  }
}

function restoreBattle(battle) {
  soloBattle = battle.state;
  soloBattle.effectCounters ??= createBattleEffectCounters();
  soloBattle.enemy = SUPPORTED_SOLO_ENEMIES.slime;
  monsterHealth = battle.health;
  battlePhase = battle.phase;
  const enemyImage = document.querySelector("#monster-image");
  document.querySelector("#battle-player-name").textContent = nickname;
  document.querySelector("#monster-name").textContent = soloEnemyName();
  document.querySelector("#battle-rules").textContent =
    "Battle restored from this browser's local save. Combat pacing and fixtures remain provisional.";
  battleLog.replaceChildren();
  battle.log.forEach(addBattleLog);
  drawBattleCharacter();
  updateHealth();
  enemyImage.onload = () => { enemyImage.hidden = false; };
  enemyImage.onerror = () => {
    enemyImage.hidden = true;
  };
  enemyImage.src = "./game-assets/slime.jpg";
  allocationForm.hidden = battlePhase !== "allocating";
  attack.disabled = battlePhase !== "active";
  flee.disabled = battlePhase !== "active";
  leaveEncounter.hidden = !["victory", "defeat"].includes(battlePhase);
  leaveEncounter.textContent = "Leave Area";
  battleMessage.textContent = battlePhase === "allocating" ? "Level increased! Allocate all five points before leaving." :
    battlePhase === "defeat" ? "Defeated. Leave the area to restore HP and MP at the provisional starting view." :
      battlePhase === "victory" ? `${soloEnemyName()} defeated! XP and gold credited.` : "Your turn. Attack or flee.";
  if (battlePhase === "allocating") updateAllocation();
  battleDialog.showModal();
  updateEncounterButton();
  if (battlePhase === "enemy-turn") startEnemyTurn();
}

document.querySelector("#reset-save").addEventListener("click", openResetSaveDialog);
document.querySelector("#reset-save-home").addEventListener("click", openResetSaveDialog);
document.querySelector("#confirm-reset-save").addEventListener("click", resetSoloSave);
document.querySelector("#cancel-reset-save").addEventListener("click", () => {
  document.querySelector("#reset-save-dialog").close();
});

const existingSave = readSoloSave();
function finishStartup() {
  document.querySelector("#startup-status").hidden = true;
  document.querySelector("#play-modes").hidden = !document.querySelector("#world").hidden;
  document.querySelector(".forum-link").hidden = false;
  document.documentElement.classList.remove("restoring-save");
}
if (existingSave) {
  void startSolo(existingSave).finally(finishStartup);
} else {
  finishStartup();
}

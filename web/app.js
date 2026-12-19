"use strict";

const status = document.querySelector("#status");
const login = document.querySelector("#login");
const register = document.querySelector("#register");
const chatForm = document.querySelector("#chat-form");
let socket = null;
let playMode = null;
let nickname = "";
let pendingNickname = "";
let failure = "";
let accountPending = false;
let encounterTimer = null;
let battleTurnTimer = null;
let encounterAvailable = true;
let battlePhase = "idle";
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
  [329, "witch"], [330, "barracks"], [23, "unresolved"], [33, "unresolved"]
]);
const soloLocations = {
  mining: { name: "Mining", automatic: true,
    description: "The native entrance opens The Mines. Mining selection, timing and resource inventory are not implemented in solo play yet.",
    destination: "The Mines", destinationKind: "interior" },
  armory: { name: "Armory", automatic: true,
    description: "The native client opens the Armory here. Inventory and equipment operations are guarded by this browser foundation; trading, stock and prices remain unimplemented.",
    destination: "Armory service view", destinationKind: "service" },
  witch: { name: "Witch", automatic: true,
    description: "The Witch offers appearance changes, not a recovered spell shop. Appearance eligibility, selection and confirmation are not implemented in solo play yet.",
    destination: "Witch appearance service", destinationKind: "service" },
  barracks: { name: "Barracks", automatic: true,
    description: "The native Barracks entrance opens the clan log, not a recovered training service. Clan data and actions are not implemented in solo play yet.",
    destination: "Barracks clan log", destinationKind: "service" },
  unresolved: { name: "Building entrance", automatic: false,
    description: "The native client offers an entrance action on this tile. Its destination and services are still unresolved.",
    destination: "Unsupported destination", destinationKind: "unresolved" }
};
const SOLO_CHARACTER_RECORD = Object.freeze({
  id: "character.solo-starter",
  maxHp: 23,
  maxMp: 0,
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
const SUPPORTED_SOLO_ENEMIES = Object.freeze({
  slime: Object.freeze({
    id: "enemy.slime",
    name: "Slime",
    hp: 5,
    power: 1,
    fixtureSource: "solo-recovered-rules",
  }),
});
// No item or equipment records have been recovered yet. Keep the catalog empty
// rather than assigning guessed IDs, slots, prices or combat effects.
const SUPPORTED_SOLO_ITEMS = Object.freeze({});
const SOLO_INVENTORY_CAPACITY = null;
const enemyTurnDelay = 550;
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
const canvas = document.querySelector("#map");
const context = canvas.getContext("2d");
const locationDialog = document.querySelector("#solo-location");
const locationEntry = document.querySelector("#location-entry");
const enterLocation = document.querySelector("#enter-location");
let soloLocationTransition = "idle";
let soloLocationReturnContext = null;

function randomInteger(minimum, maximum) {
  return Math.floor(Math.random() * (maximum - minimum + 1)) + minimum;
}

function roundEven(value) {
  const lower = Math.floor(value);
  const fraction = value - lower;
  if (fraction === 0.5) return lower % 2 === 0 ? lower : lower + 1;
  return fraction < 0.5 ? lower : lower + 1;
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
  if (!nickname || record.maxHp < 1) throw new Error("Unsupported solo character record.");
  return {
    id: record.id,
    level: record.level,
    experience: 0,
    gold: 0,
    strength: record.strength,
    defense: record.defense,
    dexterity: record.dexterity,
    intelligence: record.intelligence,
    mana: { max: record.maxMp, current: record.maxMp },
    unarmed: record.unarmed,
    dodge: record.dodge,
    parry: record.parry,
    allocations: [0, 0, 0, 0, 0, 0],
    points: 0,
    inventory: { items: [], equipment: {} },
    derivedStats: {
      attackBonus: 0,
      defenseBonus: 0,
      equipmentAttack: 0,
      equipmentDefense: 0,
    },
  };
}

function cloneSoloInventory(character) {
  if (!character?.inventory || !Array.isArray(character.inventory.items) ||
      !character.inventory.equipment || typeof character.inventory.equipment !== "object") {
    throw new Error("Unsupported solo inventory state.");
  }
  return {
    items: character.inventory.items.map((entry) => ({ itemId: entry.itemId, quantity: entry.quantity })),
    equipment: { ...character.inventory.equipment },
  };
}

function validateSoloItemRecord(item) {
  if (!item || typeof item !== "object" ||
      typeof item.id !== "string" || item.id.length === 0 ||
      typeof item.name !== "string" || item.name.length === 0 ||
      typeof item.itemClass !== "string" || item.itemClass.length === 0 ||
      !item.recoverableRecord) {
    return null;
  }
  return item;
}

function recomputeSoloDerivedStats(character) {
  if (!character) throw new Error("Solo character unavailable.");
  let equipmentAttack = 0;
  let equipmentDefense = 0;
  for (const itemId of Object.values(character.inventory.equipment)) {
    const item = SUPPORTED_SOLO_ITEMS[itemId];
    const record = validateSoloItemRecord(item);
    if (!record) throw new Error("Unknown equipped item.");
    if (record.attackBonus !== undefined) {
      if (!Number.isSafeInteger(record.attackBonus)) throw new Error("Invalid equipment attack bonus.");
      equipmentAttack += record.attackBonus;
    }
    if (record.defenseBonus !== undefined) {
      if (!Number.isSafeInteger(record.defenseBonus)) throw new Error("Invalid equipment defense bonus.");
      equipmentDefense += record.defenseBonus;
    }
  }
  character.derivedStats = {
    attackBonus: equipmentAttack,
    defenseBonus: equipmentDefense,
    equipmentAttack,
    equipmentDefense,
  };
  return character.derivedStats;
}

function getSoloInventorySnapshot(character = soloCharacter) {
  if (!character) return null;
  return {
    schemaVersion: 1,
    capacity: SOLO_INVENTORY_CAPACITY,
    quantities: "integer",
    inventory: character.inventory.items.map((entry) => ({ ...entry })),
    equipment: { ...character.inventory.equipment },
    derivedStats: { ...character.derivedStats },
    provenance: {
      items: "none-recovered",
      slots: "none-recovered",
      prices: "none-recovered",
      effects: "none-recovered",
    },
  };
}

function addSoloInventoryItem(character, itemId, quantity = 1) {
  if (!character) throw new Error("Solo character unavailable.");
  if (!Number.isSafeInteger(quantity) || quantity < 1) throw new Error("Invalid item quantity.");
  const item = validateSoloItemRecord(SUPPORTED_SOLO_ITEMS[itemId]);
  if (!item) throw new Error("Unknown or unsupported item.");
  const next = cloneSoloInventory(character);
  const existing = next.items.find((entry) => entry.itemId === itemId);
  if (existing) {
    const combined = existing.quantity + quantity;
    if (!Number.isSafeInteger(combined) || combined < 1) throw new Error("Invalid item quantity.");
    existing.quantity = combined;
  } else {
    next.items.push({ itemId, quantity });
  }
  character.inventory = next;
  recomputeSoloDerivedStats(character);
  updateInventoryView();
  return getSoloInventorySnapshot(character);
}

function removeSoloInventoryItem(character, itemId, quantity = 1) {
  if (!character) throw new Error("Solo character unavailable.");
  if (!Number.isSafeInteger(quantity) || quantity < 1) throw new Error("Invalid item quantity.");
  const next = cloneSoloInventory(character);
  const index = next.items.findIndex((entry) => entry.itemId === itemId);
  if (index === -1) throw new Error("Item is not in inventory.");
  const remaining = next.items[index].quantity - quantity;
  if (remaining < 0) throw new Error("Cannot remove more items than carried.");
  if (remaining === 0) {
    next.items.splice(index, 1);
    for (const [slot, equippedItemId] of Object.entries(next.equipment)) {
      if (equippedItemId === itemId) delete next.equipment[slot];
    }
  } else {
    next.items[index].quantity = remaining;
  }
  character.inventory = next;
  recomputeSoloDerivedStats(character);
  updateInventoryView();
  return getSoloInventorySnapshot(character);
}

function equipSoloItem(character, itemId) {
  if (!character) throw new Error("Solo character unavailable.");
  const item = validateSoloItemRecord(SUPPORTED_SOLO_ITEMS[itemId]);
  if (!item) throw new Error("Unknown or unsupported item.");
  const entry = character.inventory.items.find((candidate) => candidate.itemId === itemId);
  if (!entry || entry.quantity < 1) throw new Error("Item is not carried.");
  if (typeof item.slot !== "string" || item.slot.length === 0 ||
      item.attackBonus === undefined && item.defenseBonus === undefined) {
    throw new Error("Item has no recovered compatible equipment slot or effects.");
  }
  const next = cloneSoloInventory(character);
  next.equipment[item.slot] = itemId;
  character.inventory = next;
  recomputeSoloDerivedStats(character);
  updateInventoryView();
  return getSoloInventorySnapshot(character);
}

function unequipSoloItem(character, itemId) {
  if (!character) throw new Error("Solo character unavailable.");
  const next = cloneSoloInventory(character);
  let removed = false;
  for (const [slot, equippedItemId] of Object.entries(next.equipment)) {
    if (equippedItemId === itemId) {
      delete next.equipment[slot];
      removed = true;
    }
  }
  if (!removed) throw new Error("Item is not equipped.");
  character.inventory = next;
  recomputeSoloDerivedStats(character);
  updateInventoryView();
  return getSoloInventorySnapshot(character);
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
  const power = 2.25 * soloCharacter.dexterity + 1.75 * soloCharacter.strength +
    soloCharacter.derivedStats.attackBonus;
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
  const mitigation = Math.min((soloCharacter.defense + soloCharacter.derivedStats.defenseBonus) / 3, 95);
  let damage = Math.max(1, roundEven(
    monsterHealth.current / monsterHealth.max * soloBattle.power * (1 - mitigation / 100)));
  if (randomInteger(1, 9) === 1) damage = 0;
  const ratio = dexterityRatio();
  const roll = randomInteger(roundEven(-ratio * 10), roundEven(Math.abs(2.5 - ratio) * 1000));
  const defense = randomInteger(1, 3);
  if (defense === 1 && roll < soloCharacter.dodge) {
    damage = 0;
    addBattleLog(`You dodge the ${soloEnemyName()}'s attack.`);
  } else if (defense !== 1 && roll < soloCharacter.parry) {
    damage = roundEven(damage * 0.25);
    addBattleLog(`You parry the ${soloEnemyName()}'s attack.`);
  }
  return damage;
}

function setAccountEnabled(enabled) {
  for (const button of document.querySelectorAll("#account button")) button.disabled = !enabled;
}

function send(frame) {
  if (socket?.readyState !== WebSocket.OPEN) {
    status.textContent = "Disconnected. Reload the page to reconnect.";
    return false;
  }
  socket.send(frame);
  return true;
}

function encountersReady() {
  return playMode === "solo" || socket?.readyState === WebSocket.OPEN;
}

function validChat(message) {
  const extra = "€‚ƒ„…†‡ˆ‰Š‹ŒŽ‘’“”•–—˜™š›œžŸ";
  return [...message].every((character) => {
    const code = character.codePointAt(0);
    return (code >= 32 && code <= 126) ||
      (code >= 160 && code <= 255 && code !== 169) || extra.includes(character);
  });
}

function addChat(name, message) {
  const line = document.createElement("p");
  line.textContent = `<${name}> ${message}`;
  const chat = document.querySelector("#chat");
  chat.append(line);
  chat.scrollTop = chat.scrollHeight;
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
  const terrain = playMode === "solo" ?
    (soloEncounterTerrainReady() ? " - encounter terrain" : " - safe terrain") : "";
  const message = `Exploring Llirrem: ${mapX}, ${mapY}${terrain}`;
  const mapStatus = document.querySelector("#map-status");
  if (mapStatus.textContent !== message) mapStatus.textContent = message;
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
  const message = document.querySelector("#map-status");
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
    document.querySelector("#map-note").hidden = false;
    drawMap();
    updateEncounterButton();
    return true;
  } catch (error) {
    message.textContent = `Could not load Llirrem: ${error.message}`;
    return false;
  }
}

document.querySelector("#solo-play").addEventListener("submit", async (event) => {
  event.preventDefault();
  if (playMode !== null) return;
  const form = event.currentTarget;
  if (location.protocol !== "http:" && location.protocol !== "https:") {
    status.textContent = "Solo play needs static HTTP hosting to load the bundled assets. It does not need a Quest server or gateway.";
    return;
  }
  const name = form.elements.nickname.value.trim();
  if (!/^[A-Za-z0-9 _-]{3,20}$/.test(name)) {
    status.textContent = "Use a character name with 3-20 letters, digits, spaces, underscores or hyphens.";
    return;
  }
  playMode = "solo";
  form.querySelector("button").disabled = true;
  document.querySelector("#connect-online").disabled = true;
  status.textContent = "Loading the web app's assets...";
  if (!await loadMap()) {
    status.textContent = document.querySelector("#map-status").textContent;
    playMode = null;
    form.querySelector("button").disabled = false;
    document.querySelector("#connect-online").disabled = false;
    return;
  }
  nickname = name;
  spriteNumber = 1;
  await loadSprites();
  playerHealth = { max: SOLO_CHARACTER_RECORD.maxHp, current: SOLO_CHARACTER_RECORD.maxHp };
  soloCharacter = createSoloCharacter(name);
  updateHealth();
  updateInventoryView();
  document.querySelector("#character").textContent = nickname;
  document.querySelector("#motd").textContent = "Solo play: explore, fight Slimes, earn XP and gold, and allocate level-up points. Progress lasts until reload; no server or saved character data is used.";
  document.querySelector("#play-modes").hidden = true;
  document.querySelector("#world").hidden = false;
  document.querySelector("#chat-area").hidden = true;
  encounterStatus.textContent = "Walk in grass for a chance of a Slime encounter.";
  status.textContent = "Playing solo. Everything runs locally in this browser; progress is unsaved.";
  updateEncounterButton();
  canvas.focus();
});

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

const encounterStatus = document.querySelector("#encounter-status");
const findEncounter = document.querySelector("#find-encounter");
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
  leaveEncounter.focus();
});

function updateInventoryView() {
  if (!soloCharacter) return;
  const snapshot = getSoloInventorySnapshot(soloCharacter);
  const inventoryList = document.querySelector("#inventory-items");
  const equipmentList = document.querySelector("#equipment-items");
  inventoryList.replaceChildren();
  equipmentList.replaceChildren();
  if (snapshot.inventory.length === 0) {
    const empty = document.createElement("li");
    empty.textContent = "No supported items carried.";
    inventoryList.append(empty);
  } else {
    for (const entry of snapshot.inventory) {
      const item = SUPPORTED_SOLO_ITEMS[entry.itemId];
      const line = document.createElement("li");
      line.textContent = `${item?.name || entry.itemId} x${entry.quantity}`;
      inventoryList.append(line);
    }
  }
  if (Object.keys(snapshot.equipment).length === 0) {
    const empty = document.createElement("li");
    empty.textContent = "No equipment equipped.";
    equipmentList.append(empty);
  } else {
    for (const [slot, itemId] of Object.entries(snapshot.equipment)) {
      const item = SUPPORTED_SOLO_ITEMS[itemId];
      const line = document.createElement("li");
      line.textContent = `${slot}: ${item?.name || itemId}`;
      equipmentList.append(line);
    }
  }
  document.querySelector("#inventory-contract").textContent =
    "Snapshot v1: quantities are integers; item IDs and effects come only from recovered records. No capacity, stacking, slot, price or effect has been guessed.";
}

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
  const hp = `HP: ${playerHealth.current} / ${playerHealth.max}`;
  document.querySelector("#stats").textContent = soloCharacter ?
    `Level ${soloCharacter.level} | ${hp} | MP: ${soloCharacter.mana.current} / ${soloCharacter.mana.max} | XP: ${soloCharacter.experience} / ${experienceThreshold(soloCharacter.level)} | Gold: ${soloCharacter.gold} | STR ${soloCharacter.strength} DEF ${soloCharacter.defense} DEX ${soloCharacter.dexterity} INT ${soloCharacter.intelligence}` :
    `${hp} (local prototype)`;
  const mana = document.querySelector("#battle-player-mp");
  mana.hidden = !soloCharacter;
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
  return soloLocations[soloLocationTiles.get(tile)] || null;
}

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
  };
  document.querySelector("#location-name").textContent = location.name;
  document.querySelector("#location-description").textContent = location.description;
  document.querySelector("#location-position").textContent =
    `Destination: ${location.destination}. Browser return position: ${mapX}, ${mapY}.`;
  document.querySelector("#location-transition").textContent =
    location.destinationKind === "unresolved"
      ? "Transition unavailable: destination unresolved."
      : "Transition open: movement and encounters are paused.";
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
      ? `Returning to the browser entrance position ${soloLocationReturnContext.x}, ${soloLocationReturnContext.y}.`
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
  findEncounter.disabled = !worldMap || !!walking || !playerHealth || !encounterAvailable ||
    battlePhase !== "idle" || locationDialog.open || !encountersReady() ||
    (playMode === "solo" && !soloEncounterTerrainReady());
  const location = currentSoloLocation();
  locationEntry.hidden = !location;
  enterLocation.disabled = !!walking || battlePhase !== "idle" || locationDialog.open;
  if (location) enterLocation.textContent = `Open ${location.name}`;
}

function showEncounterError(message) {
  clearTimeout(encounterTimer);
  encounterTimer = null;
  clearTimeout(battleTurnTimer);
  battleTurnTimer = null;
  encounterAvailable = false;
  battlePhase = "error";
  battleMessage.textContent = message;
  encounterStatus.textContent = `${message} Reload to enable encounters again.`;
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
  encounterStatus.textContent = "Requesting a local encounter...";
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
    soloBattle = { enemy, power: enemy.power, fleeAttempts: 0, completed: false };
    beginEnemyBattle({ current: enemy.hp, max: enemy.hp });
    return;
  }
  if (!send("95:1:0")) {
    showEncounterError("Could not request an encounter.");
    return;
  }
  encounterTimer = setTimeout(() => {
    showEncounterError("The Quest server did not respond to the encounter request.");
  }, 10000);
}

findEncounter.addEventListener("click", requestEncounter);

function finishBattle(outcome) {
  if (soloBattle && playMode === "solo") {
    if (soloBattle.completed) return;
    soloBattle.completed = true;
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
        `${soloEnemyName()} defeated! XP and gold credited for this session.` :
    outcome === "defeat" ?
    "You were defeated. Return to the starting view to restore your local HP." :
    "You defeated the Slime! No rewards or progress are saved.";
  attack.disabled = true;
  flee.disabled = true;
  leaveEncounter.hidden = outcome === "allocating";
  leaveEncounter.textContent = playMode === "solo" ? "Leave Area" :
    outcome === "defeat" ? "Recover at starting view" : "Continue exploring";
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

function startEnemyTurn() {
  battlePhase = "enemy-turn";
  attack.disabled = true;
  flee.disabled = true;
  const enemyName = playMode === "solo" ? soloEnemyName() : "Slime";
  battleMessage.textContent = `The ${enemyName} is taking its turn...`;
  battleTurnTimer = setTimeout(() => {
    battleTurnTimer = null;
    if (battlePhase !== "enemy-turn") return;
    const damage = playMode === "solo" ? soloEnemyDamage() : 1;
    const inflicted = Math.min(damage, playerHealth.current);
    playerHealth.current = Math.max(0, playerHealth.current - damage);
    addBattleLog(`The ${enemyName} hits you for ${inflicted} HP.`);
    if (damage > 0) showBattleHit("#battle-player");
    updateHealth();
    if (playerHealth.current === 0) {
      finishBattle("defeat");
    } else {
      battlePhase = "active";
      battleMessage.textContent = "Your turn. Attack or flee.";
      attack.disabled = false;
      flee.disabled = false;
      attack.focus();
    }
  }, enemyTurnDelay);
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
  if (battlePhase === "requesting" || battlePhase === "enemy-turn" || battlePhase === "allocating") return;
  if (playMode === "solo" && battlePhase === "active") {
    attemptFlee();
    return;
  }
  clearTimeout(battleTurnTimer);
  battleTurnTimer = null;
  if (battlePhase === "defeat") {
    playerHealth.current = playerHealth.max;
    if (soloCharacter) soloCharacter.mana.current = soloCharacter.mana.max;
    mapX = Math.min(98, worldMap.width - 1);
    mapY = Math.min(101, worldMap.height - 1);
    viewX = mapX;
    viewY = mapY;
    updateHealth();
    drawMap();
    encounterStatus.textContent = soloCharacter ?
      "Recovered at the provisional starting view; HP and MP restored." :
      "Recovered at the starting view; local HP restored.";
  } else if (battlePhase === "active" || battlePhase === "fled") {
    encounterStatus.textContent = "You fled the encounter. Local HP remains unchanged.";
  } else if (battlePhase === "victory") {
    encounterStatus.textContent = `${soloEnemyName()} defeated. Battle results are local and unsaved.`;
  }
  battlePhase = "idle";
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

document.querySelector("#connect-online").addEventListener("click", () => {
  if (playMode !== null) return;
  if (location.protocol !== "http:" && location.protocol !== "https:") {
    status.textContent = "Open the app through HTTP. Connected play needs the local gateway; solo play needs only static hosting.";
    return;
  }
  playMode = "connected";
  socket = new WebSocket(`${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/ws`);
  document.querySelector("#play-modes").hidden = true;
  document.querySelector("#account").hidden = false;
  status.textContent = "Connecting to the local server...";
  attachSocketEvents();
});

function beginEnemyBattle(health) {
  monsterHealth = health;
  updateHealth();
  const enemyName = playMode === "solo" ? soloEnemyName() : "Slime";
  const image = document.querySelector("#monster-image");
  image.hidden = true;
  image.onload = () => { image.hidden = false; };
  image.onerror = () => { encounterStatus.textContent = `${enemyName} portrait unavailable; battle controls still work.`; };
  image.src = "./game-assets/slime.jpg";
  battlePhase = "active";
  addBattleLog(`A ${enemyName} appeared!`);
  battleMessage.textContent = "Your turn. Attack or flee.";
  encounterStatus.textContent = `${enemyName} battle in progress.`;
  attack.disabled = false;
  flee.disabled = false;
  attack.focus();
  document.querySelector("#battle-rules").textContent = playMode === "solo" ?
    `Recovered HP-scaled Unarmed attacks, enemy mitigation/defenses, conditional escape, rewards and allocation. Starter HP ${SOLO_CHARACTER_RECORD.maxHp}/MP ${SOLO_CHARACTER_RECORD.maxMp}, STR/DEF/DEX/INT ${SOLO_CHARACTER_RECORD.strength}/${SOLO_CHARACTER_RECORD.defense}/${SOLO_CHARACTER_RECORD.dexterity}/${SOLO_CHARACTER_RECORD.intelligence}, fixed skills (Unarmed ${SOLO_CHARACTER_RECORD.unarmed}, Dodge/Parry ${SOLO_CHARACTER_RECORD.dodge}/${SOLO_CHARACTER_RECORD.parry}), ${enemyName} HP ${soloBattle.enemy.hp}/power ${soloBattle.enemy.power}, absent equipment and 550ms alternating turns are provisional. Skill training, weapons, spells, statuses, exact VB6 numeric compatibility and saving are not implemented.` :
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

function attachSocketEvents() {
  socket.addEventListener("open", () => send("90:@%441=!*"));
  socket.addEventListener("close", () => {
    setAccountEnabled(false);
    chatForm.querySelector("button").disabled = true;
    encounterAvailable = false;
    if (battlePhase === "requesting") showEncounterError("Disconnected while requesting an encounter.");
    updateEncounterButton();
    status.textContent = failure || "Disconnected. Reload the page to reconnect.";
  });
  socket.addEventListener("error", () => { status.textContent = "Could not connect to the web gateway."; });
  socket.addEventListener("message", handleServerMessage);
}

function handleServerMessage(event) {
  const data = JSON.parse(event.data);
  if (data.error) {
    failure = data.error;
    status.textContent = data.error;
    if (battlePhase === "requesting") showEncounterError("The gateway could not complete the encounter request.");
    if (accountPending) {
      accountPending = false;
      setAccountEnabled(true);
    }
    return;
  }
  const frame = data.frame;
  if (frame === "91:1") {
    status.textContent = "Connected to the local Quest server.";
    setAccountEnabled(true);
  } else if (frame.startsWith("91:")) {
    status.textContent = "The Quest server rejected this client version.";
  } else if (frame === "newuser_success") {
    accountPending = false;
    setAccountEnabled(true);
    status.textContent = "Character created. Set its password locally before signing in.";
  } else if (frame === "93:0") {
    accountPending = false;
    setAccountEnabled(true);
    status.textContent = "That character name is already in use.";
  } else if (frame.startsWith("93:")) {
    accountPending = false;
    setAccountEnabled(true);
    status.textContent = "Character creation was rejected.";
  } else if (frame === "incorrect_login") {
    accountPending = false;
    setAccountEnabled(true);
    status.textContent = "Sign-in failed. Check your character name and local password.";
  } else if (frame === "correct_login") {
    accountPending = false;
    nickname = pendingNickname;
    document.querySelector("#character").textContent = nickname;
    document.querySelector("#account").hidden = true;
    document.querySelector("#world").hidden = false;
    status.textContent = "Signed in. World data is provisional.";
    for (const command of ["otbag", "lbp", "load_motd", "getweather"]) send(command);
    loadMap();
    loadSprites();
  } else if (frame.startsWith("load_motd:")) {
    document.querySelector("#motd").textContent = frame.slice("load_motd:".length);
  } else if (frame.startsWith("travelbag:")) {
    const fields = frame.split(":");
    if (fields.length > 5 && /^\d+$/.test(fields[4]) && /^\d+$/.test(fields[5]) &&
        Number.isSafeInteger(Number(fields[4])) && Number.isSafeInteger(Number(fields[5])) &&
        Number(fields[4]) > 0 && Number(fields[5]) > 0 && Number(fields[5]) <= Number(fields[4])) {
      if (!playerHealth) {
        playerHealth = { max: Number(fields[4]), current: Number(fields[5]) };
        updateHealth();
        encounterStatus.textContent = "Walk in grass for a chance of a Slime encounter.";
        updateEncounterButton();
      }
    } else {
      encounterStatus.textContent = "Valid character HP was not received; encounters are unavailable.";
    }
  } else if (frame.startsWith("spritenum:")) {
    const number = Number(frame.slice("spritenum:".length));
    if (Number.isInteger(number) && number >= 1 && number <= 44) {
      spriteNumber = number;
      if (sprites) document.querySelector("#sprite-status").textContent = "";
      if (worldMap) drawMap();
    } else {
      spriteNumber = 0;
      document.querySelector("#sprite-status").textContent = "The server returned an unsupported sprite index; using a dot.";
      if (worldMap) drawMap();
    }
    drawBattleCharacter();
  } else if (frame.startsWith("23:")) {
    if (battlePhase !== "requesting") {
      console.warn("Ignoring an unexpected encounter response.");
      return;
    }
    clearTimeout(encounterTimer);
    encounterTimer = null;
    const fields = frame.split(":");
    const supportedEnemy = SUPPORTED_SOLO_ENEMIES.slime;
    if (fields.length < 6 || fields[1] !== supportedEnemy.name || !/^\d+$/.test(fields[2]) ||
        !/^\d+$/.test(fields[3]) || !Number.isSafeInteger(Number(fields[2])) ||
        !Number.isSafeInteger(Number(fields[3])) || Number(fields[2]) <= 0 ||
        Number(fields[2]) > Number(fields[3]) || fields[5] !== "0") {
      showEncounterError("The server returned an unsupported encounter.");
      return;
    }
    beginEnemyBattle({ current: Number(fields[2]), max: Number(fields[3]) });
  } else if (frame.startsWith("1:")) {
    const separator = frame.indexOf(":", 2);
    if (separator !== -1) addChat(frame.slice(2, separator), frame.slice(separator + 1));
  }
}

login.addEventListener("submit", (event) => {
  event.preventDefault();
  const name = login.elements.nickname.value.trim();
  const password = login.elements.password.value;
  if (!/^[A-Za-z0-9 _-]{3,20}$/.test(name) || !/^[A-Za-z0-9]{1,12}$/.test(password)) {
    status.textContent = "Enter a valid character name and password (letters and digits only).";
    return;
  }
  pendingNickname = name;
  if (send(`88:${name}:${password}`)) {
    accountPending = true;
    setAccountEnabled(false);
  }
  login.elements.password.value = "";
});

register.addEventListener("submit", (event) => {
  event.preventDefault();
  const name = register.elements.nickname.value;
  if (name !== name.trim() || name.toLowerCase() === "server") {
    status.textContent = "Choose a name without leading or trailing spaces; Server is reserved.";
    return;
  }
  if (send(`29:${name}:a@b.invalid:${register.elements.gender.value}:${register.elements.race.value}`)) {
    accountPending = true;
    setAccountEnabled(false);
  }
});

chatForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const message = chatForm.elements.message.value.trim();
  if (!message) return;
  if (!validChat(message)) {
    status.textContent = "Chat supports Windows-1252 text, without control characters or ©.";
    return;
  }
  if (send(`1:${message}`)) {
    addChat(nickname, message);
    chatForm.reset();
  }
});

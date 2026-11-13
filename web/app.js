"use strict";

const status = document.querySelector("#status");
const login = document.querySelector("#login");
const register = document.querySelector("#register");
const chatForm = document.querySelector("#chat-form");
const socket = new WebSocket(`ws://${location.host}/ws`);
let nickname = "";
let pendingNickname = "";
let failure = "";
let accountPending = false;
let encounterTimer = null;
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
const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");
const canvas = document.querySelector("#map");
const context = canvas.getContext("2d");

function setAccountEnabled(enabled) {
  for (const button of document.querySelectorAll("#account button")) button.disabled = !enabled;
}

function send(frame) {
  if (socket.readyState !== WebSocket.OPEN) {
    status.textContent = "Disconnected. Reload the page to reconnect.";
    return false;
  }
  socket.send(frame);
  return true;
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
  if (sprites && spriteNumber >= 1 && spriteNumber <= sprites.width / 72) {
    context.drawImage(sprites, (spriteNumber - 1) * 72 + spriteFrame * 24, spriteDirection * 32,
      24, 32, centerX + 4, centerY, 24, 32);
  } else {
    context.fillStyle = "#ffdc67";
    context.strokeStyle = "#24200d";
    context.lineWidth = 2;
    context.beginPath();
    context.arc(centerX + 16, centerY + 16, 7, 0, Math.PI * 2);
    context.fill();
    context.stroke();
  }
  const message = `Exploring Llirrem: ${mapX}, ${mapY}`;
  const mapStatus = document.querySelector("#map-status");
  if (mapStatus.textContent !== message) mapStatus.textContent = message;
}

function startStep(direction) {
  const [dx, dy] = directions[direction];
  spriteDirection = dy < 0 ? 0 : dx > 0 ? 1 : dy > 0 ? 2 : 3;
  const targetX = Math.max(0, Math.min(worldMap.width - 1, mapX + dx));
  const targetY = Math.max(0, Math.min(worldMap.height - 1, mapY + dy));
  if (targetX === mapX && targetY === mapY) {
    spriteFrame = 1;
    drawMap();
    return;
  }
  walking = { fromX: mapX, fromY: mapY, targetX, targetY, started: null };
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
    const next = [...heldDirections].at(-1) || queuedDirection;
    queuedDirection = null;
    if (next) startStep(next);
  } else {
    drawMap();
    requestAnimationFrame(animateStep);
  }
}

function requestStep(direction) {
  if (!worldMap) return;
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
    image.src = "/game-assets/sprites.bmp";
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
  } catch (error) {
    message.textContent = "Character artwork is unavailable; using a dot. Check the installed Quest client.exe.";
  }
}

async function loadMap() {
  const message = document.querySelector("#map-status");
  try {
    const response = await fetch("/game-assets/llirrem.qmp");
    if (!response.ok) throw new Error("Map unavailable. Start the gateway with --assets-dir pointing to the installed Quest folder.");
    const bytes = new Uint8Array(await response.arrayBuffer());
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
    image.src = "/game-assets/standard2.bmp";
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
  } catch (error) {
    message.textContent = `Could not load Llirrem: ${error.message}`;
  }
}

const directions = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };
document.querySelector("#map-controls").addEventListener("click", (event) => {
  const direction = event.target.closest("button")?.dataset.direction;
  if (directions[direction]) requestStep(direction);
});
const arrowDirections = { ArrowUp: "up", ArrowDown: "down", ArrowLeft: "left", ArrowRight: "right" };
document.addEventListener("keydown", (event) => {
  if (!worldMap || event.altKey || event.ctrlKey || event.metaKey ||
      (event.target instanceof Element &&
       (event.target.closest("input, textarea, select") || event.target.isContentEditable))) return;
  const direction = arrowDirections[event.key];
  if (direction) {
    event.preventDefault();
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
findEncounter.addEventListener("click", () => {
  if (send("95:1:0")) {
    findEncounter.disabled = true;
    encounterStatus.textContent = "Requesting a local encounter...";
    encounterTimer = setTimeout(() => {
      encounterStatus.textContent = "The Quest server did not respond to the encounter request.";
      findEncounter.disabled = false;
      encounterTimer = null;
    }, 10000);
  }
});
document.querySelector("#leave-encounter").addEventListener("click", () => {
  document.querySelector("#encounter").hidden = true;
  encounterStatus.textContent = "Encounter closed locally; combat is not implemented.";
  findEncounter.disabled = socket.readyState !== WebSocket.OPEN;
});

socket.addEventListener("open", () => send("90:@%441=!*"));
socket.addEventListener("close", () => {
  setAccountEnabled(false);
  chatForm.querySelector("button").disabled = true;
  findEncounter.disabled = true;
  clearTimeout(encounterTimer);
  status.textContent = failure || "Disconnected. Reload the page to reconnect.";
});
socket.addEventListener("error", () => { status.textContent = "Could not connect to the web gateway."; });
socket.addEventListener("message", (event) => {
  const data = JSON.parse(event.data);
  if (data.error) {
    failure = data.error;
    status.textContent = data.error;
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
    if (fields.length > 5) document.querySelector("#stats").textContent = `HP: ${fields[5]} / ${fields[4]}`;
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
  } else if (frame.startsWith("23:")) {
    clearTimeout(encounterTimer);
    encounterTimer = null;
    const fields = frame.split(":");
    if (fields.length < 6 || !fields[1] || !/^\d+$/.test(fields[2]) || !/^\d+$/.test(fields[3]) || fields[5] !== "0") {
      encounterStatus.textContent = "The server returned an unsupported encounter.";
      findEncounter.disabled = false;
      return;
    }
    document.querySelector("#monster-name").textContent = fields[1];
    document.querySelector("#monster-hp").textContent = `HP: ${fields[2]} / ${fields[3]}`;
    const image = document.querySelector("#monster-image");
    image.hidden = true;
    image.alt = fields[1];
    image.onload = () => { image.hidden = false; };
    image.onerror = () => { encounterStatus.textContent = "Portrait unavailable; install the local Monster Pack."; };
    if (fields[1] === "Slime") image.src = "/game-assets/slime.jpg";
    else encounterStatus.textContent = "No local portrait is available for this encounter.";
    document.querySelector("#encounter").hidden = false;
    if (fields[1] === "Slime") encounterStatus.textContent = "Local encounter received. Combat is not implemented.";
  } else if (frame.startsWith("1:")) {
    const separator = frame.indexOf(":", 2);
    if (separator !== -1) addChat(frame.slice(2, separator), frame.slice(separator + 1));
  }
});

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

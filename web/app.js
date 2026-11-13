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

socket.addEventListener("open", () => send("90:@%441=!*"));
socket.addEventListener("close", () => {
  setAccountEnabled(false);
  chatForm.querySelector("button").disabled = true;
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
  } else if (frame.startsWith("load_motd:")) {
    document.querySelector("#motd").textContent = frame.slice("load_motd:".length);
  } else if (frame.startsWith("travelbag:")) {
    const fields = frame.split(":");
    if (fields.length > 5) document.querySelector("#stats").textContent = `HP: ${fields[5]} / ${fields[4]}`;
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

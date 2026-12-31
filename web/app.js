// The behaviour of the student support page. It has no outside library.
"use strict";

const $ = (selector, root = document) => root.querySelector(selector);

const TOPICS = [
  { name: "Studies", icon: "graduation-cap", colour: "yellow", questions: [
    "What grade do I need to pass a module?",
    "Can I take a long break from my studies?",
    "I keep putting off my work."] },
  { name: "Exams and time", icon: "calendar-clock", colour: "sky", questions: [
    "My hands shake when the exam starts.",
    "How should I plan my revision?",
    "What must a medical certificate have?"] },
  { name: "How I feel", icon: "heart", colour: "pink", questions: [
    "I miss home.",
    "How can I look after myself this semester?",
    "I can't follow the lectures in English."] },
  { name: "Finding help", icon: "users", colour: "green", questions: [
    "My friend has become very quiet. How can I help?",
    "What happens at a first counselling meeting?",
    "Is there a medical centre at KDU?"] },
  { name: "Money", icon: "wallet", colour: "coral", questions: [
    "Am I allowed to have a part-time job?",
    "How do I make a monthly budget?",
    "How does the student loan scheme work?"] },
];

const LABELS = {
  "KDU official": ["green", "A summary of a document published by KDU."],
  "Public guidance": ["sky", "Advice from another public organisation."],
  "Synthetic sample": ["coral", "Written for this project. It is not a real KDU document, and its contacts are invented."],
};

// The page shows these steps. Each one ends when the server reports it.
const STEPS = [
  ["Checking that you are safe", /^Crisis check/],
  ["Understanding what you need", /^(Concern|Ontology|Unclear)/],
  ["Looking in the documents", /^(Passage|Search)/],
  ["Writing your answer", /^Answer/],
];

const URGENT = "If you need urgent help, call 1926 or 1333 now.";

let lastQuestion = "";   // helps the chatbot to understand a follow-up
let waiting = false;
let chatNumber = 0;      // a reply to an older chat is thrown away

// ---------- Small helpers ----------

// Make an element. Text is always added as text, never as HTML.
function make(tag, options = {}, ...children) {
  const element = document.createElement(tag);
  for (const [name, value] of Object.entries(options)) {
    if (name === "onclick") element.addEventListener("click", value);
    else if (value !== undefined) element.setAttribute(name, value);
  }
  element.append(...children);
  return element;
}

function icon(name) {
  const space = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(space, "svg");
  const use = document.createElementNS(space, "use");
  use.setAttribute("href", `icons.svg#${name}`);
  svg.setAttribute("aria-hidden", "true");
  svg.append(use);
  return svg;
}

const face = () => make("img", { src: "face.svg", alt: "Chatbot" });

// ---------- Topics with example questions ----------

function topicPicker(place, first) {
  const tabs = make("div", { class: "tabs" });
  const questions = make("div", { class: "questions" });
  const show = topic => {
    [...tabs.children].forEach((tab, number) =>
      tab.setAttribute("aria-expanded", TOPICS[number] === topic));
    questions.replaceChildren(...topic.questions.map(text =>
      make("button", { type: "button", class: "question", onclick: () => ask(text) },
        make("span", {}, text), icon("chevron-right"))));
  };
  tabs.append(...TOPICS.map(topic => make("button",
    { type: "button", class: `tab ${topic.colour}`, onclick: () => show(topic) },
    icon(topic.icon), make("span", {}, topic.name))));
  place.replaceChildren(tabs, questions);
  if (first) show(first);
}

// ---------- The text of a reply ----------

// Turn **bold** and [1] into elements, and leave the rest as text
function inline(text, sources) {
  return text.split(/(\*\*.+?\*\*|\[\d+\])/).filter(Boolean).map(part => {
    if (/^\*\*.+\*\*$/.test(part)) return make("strong", {}, part.slice(2, -2));
    const source = /^\[\d+\]$/.test(part)
      && sources.find(item => item.number === Number(part.slice(1, -1)));
    if (!source) return part;
    return make("button", { type: "button", class: "cite", onclick: () => openSource(source),
      "aria-label": `Open source ${source.number}` }, String(source.number));
  });
}

function richText(text, sources) {
  const box = make("div", { class: "text" });
  for (const block of text.trim().split(/\n\s*\n/)) {
    let list = null;
    let paragraph = null;
    for (const line of block.split("\n")) {
      const item = line.match(/^\s*(?:[-*•]|\d+\.)\s+(.*)/);
      if (item) {
        if (!list) box.append(list = make("ul"));
        list.append(make("li", {}, ...inline(item[1], sources)));
        paragraph = null;
      } else if (line.trim()) {
        if (!paragraph) box.append(paragraph = make("p"));
        else paragraph.append(" ");
        paragraph.append(...inline(line.trim(), sources));
        list = null;
      }
    }
  }
  return box;
}

// ---------- The parts below a reply ----------

const block = (name, title, ...content) => make("section", { class: "block" },
  make("h3", {}, icon(name), title), ...content);

function people(referrals) {
  return block("heart-handshake", "People who can help you",
    make("div", { class: "people" }, ...referrals.map(service =>
      make("div", { class: "person" }, make("strong", {}, service.title), service.contact))));
}

function sourceList(sources) {
  return block("book-open", "Where this comes from",
    make("div", { class: "sources" }, ...sources.map(source =>
      make("button", { type: "button", class: "chip", onclick: () => openSource(source) },
        make("b", {}, String(source.number)),
        make("span", {}, make("strong", {}, source.title),
          make("span", { class: `label ${(LABELS[source.label] || ["sky"])[0]}` }, source.label)),
        icon("chevron-right")))));
}

function openSource(source) {
  const [colour, meaning] = LABELS[source.label] || ["sky", ""];
  const links = source.url.split("; ").filter(url => /^https?:\/\//.test(url));
  $("#source-title").textContent = `Source ${source.number}`;
  $("#source-body").replaceChildren(
    make("h3", {}, source.title),
    make("span", { class: `badge ${colour}` }, source.label),
    make("p", {}, meaning),
    make("div", { class: "quote" }, make("strong", {}, source.heading), make("br"), source.text),
    make("p", {}, `Published: ${source.published}`),
    ...links.map(url => make("a", { class: "open", href: url, target: "_blank", rel: "noopener noreferrer" },
      "Open the original", icon("external-link"))));
  $("#source").showModal();
}

function tracePath(trace) {
  return block("route", "How this reply was made",
    make("div", { class: "trace" }, make("dl", {}, ...trace.map(([step, decision]) =>
      make("div", {}, make("dt", {}, step), make("dd", {}, decision))))));
}

function actions(result) {
  const plain = result.text.replace(/\*\*/g, "").replace(/\s*\[\d+\]/g, "");
  const bar = make("div", { class: "after" });
  const english = !/[\u0B80-\u0DFF]/.test(plain);   // no Sinhala or Tamil letters
  if ("speechSynthesis" in window && english) {
    const listen = make("button", { type: "button" }, icon("volume-2"), "Listen");
    listen.addEventListener("click", () => readAloud(plain, listen));
    bar.append(listen);
  }
  const copy = make("button", { type: "button" }, icon("copy"), "Copy");
  copy.addEventListener("click", async () => {
    await navigator.clipboard.writeText(plain);
    copy.replaceChildren(icon("check"), "Copied");
    setTimeout(() => copy.replaceChildren(icon("copy"), "Copy"), 2000);
  });
  bar.append(copy, make("span", {},
    `${result.seconds.toFixed(1)} s · ontology ${result.ontology ? "on" : "off"}`));
  return bar;
}

function readAloud(text, button) {
  const silent = () => button.replaceChildren(icon("volume-2"), "Listen");
  const speaking = speechSynthesis.speaking;
  speechSynthesis.cancel();
  if (speaking && button.textContent === "Stop") return silent();
  const speech = new SpeechSynthesisUtterance(text);
  // Only voices of this computer, so that no text leaves it
  speech.voice = speechSynthesis.getVoices().find(voice =>
    voice.localService && voice.lang.startsWith("en")) || null;
  if (!speech.voice) return button.replaceChildren(icon("volume-2"), "No voice on this device");
  speech.lang = speech.voice.lang;
  speech.rate = 0.95;
  speech.onend = speech.onerror = silent;
  button.replaceChildren(icon("square"), "Stop");
  speechSynthesis.speak(speech);
}

// ---------- A reply ----------

function showReply(place, result) {
  const crisis = result.kind === "crisis";
  const body = make("div", {}, richText(result.text, result.sources));
  if (crisis) body.append($("#help .calls").cloneNode(true));
  if (result.kind === "unclear") {
    const picker = make("div", { class: "picker" });
    topicPicker(picker);
    body.append(picker);
  }
  if (result.referrals.length) body.append(people(result.referrals));
  if (result.sources.length) body.append(sourceList(result.sources));
  if ($("#show-trace").checked && result.trace.length) body.append(tracePath(result.trace));
  body.append(actions(result));
  place.classList.toggle("crisis", crisis);
  place.replaceChildren(face(), body);
}

function showProblem(place, text) {
  const again = make("button", { type: "button", class: "open", onclick: () => ask(lastQuestion) }, "Try again");
  place.replaceChildren(face(), make("div", {}, richText(`${text}\n\n${URGENT}`, []),
    make("div", { class: "block" }, again)));
}

// ---------- Asking ----------

function waitingSteps() {
  const list = make("ol", { class: "steps", "aria-label": "Please wait" },
    ...STEPS.map(([text], number) => make("li", { class: number ? "" : "now" }, text)));
  const finish = step => {
    const number = STEPS.findIndex(([, pattern]) => pattern.test(step));
    [...list.children].forEach((item, place) => {
      if (place <= number) item.className = "done";
      else if (place === number + 1) item.className = "now";
    });
  };
  return [list, step => /^(Crisis|Concern|Ontology|Unclear|Passage|Search|Answer)/.test(step) && finish(step)];
}

// Read the reply line by line, while the server still works on it
async function readLines(response, onEvent) {
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let rest = "";
  for (;;) {
    const { value, done } = await reader.read();
    if (done) break;
    const lines = (rest + value).split("\n");
    rest = lines.pop();
    lines.filter(Boolean).forEach(line => onEvent(JSON.parse(line)));
  }
}

async function ask(text) {
  const message = text.trim();
  if (!message || waiting) return;
  const chat = chatNumber;
  const earlier = lastQuestion;
  setWaiting(true);
  showChat();
  lastQuestion = message;

  const mine = make("div", { class: "me" }, message);
  const [steps, stepDone] = waitingSteps();
  const reply = make("article", { class: "bot" }, face(), steps);
  $("#log").append(mine, reply);
  mine.scrollIntoView({ block: "start" });

  let result = null;
  try {
    const response = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, earlier, ontology: $("#use-ontology").checked }),
    });
    if (!response.ok) throw new Error(`Status ${response.status}`);
    await readLines(response, event => {
      if (event.step) stepDone(event.step);
      if (event.result) result = event.result;
    });
  } catch (problem) {
    console.error(problem);
  }
  if (chat !== chatNumber) return;
  if (result) showReply(reply, result);
  else showProblem(reply, "Sorry, something went wrong. Check that the chatbot is still running.");
  setWaiting(false);
  mine.scrollIntoView({ block: "start" });
}

function setWaiting(on) {
  waiting = on;
  document.querySelectorAll(".ask button").forEach(button => { button.disabled = on; });
}

// ---------- The two views ----------

function showChat() {
  document.body.dataset.view = "chat";
  $("#home").hidden = true;
  $("#chat").hidden = false;
}

function newChat() {
  chatNumber += 1;
  lastQuestion = "";
  if ("speechSynthesis" in window) speechSynthesis.cancel();
  setWaiting(false);
  $("#log").replaceChildren();
  document.body.dataset.view = "home";
  $("#chat").hidden = true;
  $("#home").hidden = false;
  window.scrollTo(0, 0);
  $("#home-question").focus({ preventScroll: true });
}

// ---------- Settings: only these two choices are stored ----------

function useSetting(name, value) {
  document.documentElement.dataset[name] = value;
  const input = $(`input[name="${name}"][value="${value}"]`);
  if (input) input.checked = true;
}

for (const name of ["size", "theme"]) {
  const saved = localStorage.getItem(name);
  if (saved) useSetting(name, saved);
  document.querySelectorAll(`input[name="${name}"]`).forEach(input =>
    input.addEventListener("change", () => {
      useSetting(name, input.value);
      localStorage.setItem(name, input.value);
    }));
}

// ---------- Start ----------

document.querySelectorAll(".ask").forEach(form => {
  const box = $("textarea", form);
  const fit = () => {
    box.style.height = "auto";
    box.style.height = `${box.scrollHeight}px`;
  };
  form.addEventListener("submit", event => {
    event.preventDefault();
    if (waiting) return;
    const text = box.value;
    box.value = "";
    fit();
    ask(text);
  });
  box.addEventListener("input", fit);
  box.addEventListener("keydown", event => {
    if (event.key === "Enter" && !event.shiftKey && !event.isComposing) {
      event.preventDefault();
      form.requestSubmit();
    }
  });
});

$("#open-help").addEventListener("click", () => $("#help").showModal());
$("#open-settings").addEventListener("click", () => $("#settings").showModal());
$("#new-chat").addEventListener("click", newChat);
$("#go-home").addEventListener("click", newChat);
document.querySelectorAll("dialog").forEach(dialog => {
  $(".close", dialog).addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", event => {      // a click beside the window
    if (event.target === dialog) dialog.close();
  });
});
topicPicker($("#home-picker"), TOPICS[0]);

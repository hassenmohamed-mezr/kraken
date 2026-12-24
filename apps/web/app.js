// ---------- The pieces of the system ----------
// x and y are positions in the 600 x 640 drawing. "todo" is shown as the next step.
const PIECES = [
  { id: "web", name: "الواجهة", x: 112, y: 88, todo: "" },
  { id: "head", name: "الراس", x: 92, y: 330, todo: "شغّل خدمة head من Docker." },
  { id: "tools", name: "الأدوات", x: 508, y: 330, todo: "شغّل خدمة tools من Docker." },
  { id: "odoo", name: "Odoo", x: 450, y: 556, todo: "شغّل Odoo من Docker." },
  { id: "adapter", name: "الـ Adapter", x: 150, y: 556, todo: "اكتب أول دالة تجيب كمية منتج من Odoo." },
  { id: "agent", name: "الوكيل", x: 488, y: 88, todo: "وصّل الـ LLM بأول أداة." },
];
const lit = new Set();

const $ = (selector) => document.querySelector(selector);

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text) node.textContent = text;
  return node;
}

for (const piece of PIECES) {
  const item = el("li");
  item.id = `piece-${piece.id}`;
  item.style.left = `${(piece.x / 600) * 100}%`;
  item.style.top = `${(piece.y / 640) * 100}%`;
  item.append(el("b", "", piece.name), el("span", "", "لسه"));
  $("#pieces").append(item);
}

function showPieces(state) {
  for (const { id } of PIECES) {
    const on = state[id] === true;
    const item = $(`#piece-${id}`);
    item.classList.toggle("on", on);
    item.classList.toggle("new", on && !lit.has(id));
    item.querySelector("span").textContent = on ? "شغالة" : "لسه";
    $(`[data-arm="${id}"]`).classList.toggle("on", on);
    if (on) lit.add(id);
    else lit.delete(id);
  }
  const next = PIECES.find(({ id }) => !lit.has(id));
  $(".sea").classList.toggle("awake", !next);
  $("#score").textContent = next
    ? `${lit.size} من ${PIECES.length} قطع شغالة`
    : "كراكان صحي!";
  $("#next").textContent = next ? `القطعة الجاية: ${next.name}. ${next.todo}` : "كل القطع راكبة على بعض.";
}

async function checkPieces() {
  let state = {};
  try {
    const response = await fetch("/api/pieces");
    if (response.ok) state = await response.json();
  } catch {
    // The head service is stopped: only the page itself is lit.
  }
  showPieces({ ...state, web: true });
}

// ---------- The chat ----------
const log = $("#log");

function addMessage(who, text) {
  const box = el("div", `msg ${who}`);
  if (text) box.append(el("p", "", text));
  log.append(box);
  log.scrollTop = log.scrollHeight;
  return box;
}

async function post(path, body) {
  const response = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body ?? {}),
  });
  if (!response.ok) throw new Error(String(response.status));
  return response.json();
}

async function ask(path, body) {
  const box = addMessage("kraken", "ثانية واحدة…");
  try {
    const answer = await post(path, body);
    box.remove();
    showAnswer(answer);
    return true;
  } catch {
    box.firstChild.textContent = "مش عارف أوصل لراس كراكان. اتأكد إن Docker شغال وجرب تاني.";
    return false;
  }
}

// Buttons work once. If the request fails they are enabled again.
function addActions(box, buttons) {
  const row = el("div", "actions");
  for (const { label, main, run } of buttons) {
    const button = el("button", main ? "main" : "", label);
    button.type = "button";
    button.onclick = async () => {
      const all = row.querySelectorAll("button");
      all.forEach((item) => (item.disabled = true));
      if (!(await run())) all.forEach((item) => (item.disabled = false));
    };
    row.append(button);
  }
  box.append(row);
}

function showAnswer(answer) {
  const box = addMessage("kraken", answer.text);

  if (answer.kind === "question") {
    addActions(box, answer.options.map((option) => ({
      label: option.label,
      run: () => {
        addMessage("me", option.label);
        return ask("/api/messages", {
          text: option.label,
          role: $("#role").value,
          choice: { request_id: answer.request_id, option_id: option.id },
        });
      },
    })));
  }

  if (answer.kind === "preview") {
    const { preview } = answer;
    box.classList.add("preview");
    box.append(el("h2", "", preview.title));
    const list = el("dl");
    for (const [name, value] of preview.lines) list.append(el("dt", "", name), el("dd", "", value));
    box.append(list);
    for (const warning of preview.warnings) box.append(el("p", "warning", warning));
    const path = `/api/operations/${encodeURIComponent(preview.operation_id)}`;
    addActions(box, [
      { label: "تأكيد", main: true, run: () => ask(`${path}/confirm`) },
      { label: "إلغاء", run: () => ask(`${path}/cancel`) },
    ]);
  }

  if (answer.tool) {
    const used = el("span", "used", "الأداة: ");
    used.append(el("bdi", "", answer.tool));
    box.append(used);
  }
  log.scrollTop = log.scrollHeight;
}

function send(text) {
  if (!text.trim()) return;
  addMessage("me", text);
  ask("/api/messages", { text, role: $("#role").value });
}

$("#form").onsubmit = (event) => {
  event.preventDefault();
  send($("#text").value);
  $("#text").value = "";
};
$("#ideas").onclick = (event) => {
  if (event.target.matches("button")) send(event.target.textContent);
};
$("#role").onchange = (event) => {
  const name = event.target.selectedOptions[0].textContent;
  addMessage("kraken", `دلوقتي بتجرب بحساب: ${name}.`);
};

// ---------- Masks ----------
const MASKS = ["deep", "paper"];
function wear(mask) {
  document.documentElement.dataset.mask = mask;
  try { localStorage.setItem("kraken-mask", mask); } catch { /* private window */ }
}
$("#mask").onclick = () => {
  const now = MASKS.indexOf(document.documentElement.dataset.mask);
  wear(MASKS[(now + 1) % MASKS.length]);
};
try {
  const saved = localStorage.getItem("kraken-mask");
  if (MASKS.includes(saved)) wear(saved);
} catch { /* private window */ }

addMessage("kraken", "أهلاً، أنا كراكان. قولي عايز إيه وأنا أعمله.");
checkPieces();
setInterval(checkPieces, 5000);

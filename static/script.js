/* ==========================================================
   AI Interviewer - page logic
   ========================================================== */

/* ---------- 1. Small helpers ---------- */

// Shortcut: $("email") means "find the element with id=email"
const $ = (id) => document.getElementById(id);

// Show one screen and hide the other three
const SCREENS = ["auth", "home", "room", "report"];
function show(name) {
  SCREENS.forEach((screen) => {
    $(screen).classList.toggle("hidden", screen !== name);
  });
}

// Make text safe before putting it on the page (blocks fake HTML tricks)
function esc(text) {
  const replacements = {
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  };
  return String(text ?? "").replace(/[&<>"']/g, (ch) => replacements[ch]);
}

/* ---------- 2. Memory of the current visit ---------- */

let token = localStorage.getItem("token"); // login badge saved in the browser
let mode = "login";                        // "login" or "register"
let interviewId = null;                    // which interview is running now
let totalQuestions = 5;                    // how many questions this interview has

/* ---------- 3. Talking to the backend ---------- */

// Sends a request to our Python server and returns its answer
async function api(path, options = {}) {
  const headers = { Authorization: "Bearer " + token };

  // JSON bodies need this label; file uploads (FormData) set their own
  if (options.body && !(options.body instanceof FormData)) {
    headers["Content-Type"] = "application/json";
  }

  const response = await fetch("/api" + path, { ...options, headers });
  const data = await response.json().catch(() => ({}));

  // 401 means "not logged in or badge expired": send the user to login
  if (response.status === 401 && token) {
    logout();
  }

  if (!response.ok) {
    const message =
      typeof data.detail === "string"
        ? data.detail
        : "Please check your input and try again.";
    throw new Error(message);
  }
  return data;
}

/* ---------- 4. Login, register, logout ---------- */

function logout() {
  token = null;
  localStorage.removeItem("token");
  $("who").innerHTML = "";
  show("auth");
}

function loggedIn() {
  $("who").innerHTML = '<button class="ghost" id="out">Log out</button>';
  $("out").onclick = logout;
  home();
}

// "Create an account instead" / "I already have an account" button
$("swap").onclick = () => {
  mode = mode === "login" ? "register" : "login";
  const isLogin = mode === "login";
  $("authTitle").textContent = isLogin ? "Log in" : "Create your account";
  $("authBtn").textContent = isLogin ? "Log in" : "Create account";
  $("swap").textContent = isLogin
    ? "Create an account instead"
    : "I already have an account";
};

// Main login / register button
$("authBtn").onclick = async () => {
  $("authErr").textContent = "";
  $("authBtn").disabled = true;
  try {
    const data = await api("/" + mode, {
      method: "POST",
      body: JSON.stringify({ email: $("email").value, password: $("pw").value }),
    });
    token = data.token;
    localStorage.setItem("token", token);
    loggedIn();
  } catch (error) {
    $("authErr").textContent = error.message;
  } finally {
    $("authBtn").disabled = false;
  }
};

/* ---------- 5. Dashboard (start form + past interviews) ---------- */

async function home() {
  show("home");
  $("hist").textContent = "Loading…";
  try {
    const rows = await api("/interviews");

    if (rows.length === 0) {
      $("hist").textContent = "No interviews yet. Start your first one above.";
      return;
    }

    $("hist").innerHTML = rows
      .map((r) => {
        const action = r.status === "done" ? "view report" : "unfinished";
        return `
          <div class="hist" data-id="${r.id}" data-s="${r.status}">
            <span>${esc(r.role)} <span class="meta">(${esc(r.level)})</span></span>
            <span class="meta">${esc(r.date)}, ${action}</span>
          </div>`;
      })
      .join("");

    // Clicking a finished interview opens its report
    document.querySelectorAll(".hist").forEach((row) => {
      row.onclick = () => {
        if (row.dataset.s === "done") {
          openReport(row.dataset.id);
        } else {
          $("homeErr").textContent =
            "Unfinished interviews can't be resumed yet. Start a new one.";
        }
      };
    });
  } catch (error) {
    $("hist").textContent = error.message;
  }
}

// Choosing a PDF: the server reads the text and we fill the resume box
$("pdf").onchange = async (event) => {
  const file = event.target.files[0];
  if (!file) return;

  $("homeErr").textContent = "Reading PDF…";
  const form = new FormData();
  form.append("file", file);
  try {
    const data = await api("/extract-pdf", { method: "POST", body: form });
    $("resume").value = data.text;
    $("homeErr").textContent = "";
  } catch (error) {
    $("homeErr").textContent = error.message;
  }
};

// "Start interview" button
$("startBtn").onclick = async () => {
  $("homeErr").textContent = "";
  $("startBtn").disabled = true;
  try {
    const data = await api("/interviews", {
      method: "POST",
      body: JSON.stringify({
        role: $("role").value,
        level: $("level").value,
        total: Number($("total").value),
        jd: $("jd").value,
        resume: $("resume").value,
      }),
    });
    interviewId = data.id;
    askQuestion(data.question, data.number, data.total);
  } catch (error) {
    $("homeErr").textContent = error.message;
  } finally {
    $("startBtn").disabled = false;
  }
};

/* ---------- 6. Interview room ---------- */

function askQuestion(question, number, total) {
  totalQuestions = total;
  show("room");
  $("progress").textContent = `Question ${number} of ${total}`;
  $("question").textContent = question;
  $("ans").value = "";
  $("fb").classList.add("hidden");
  $("ans").focus();
}

// "Submit answer" button
$("ansBtn").onclick = async () => {
  $("roomErr").textContent = "";
  $("ansBtn").disabled = true;
  $("ansBtn").textContent = "Scoring…";
  try {
    const data = await api(`/interviews/${interviewId}/answer`, {
      method: "POST",
      body: JSON.stringify({ answer: $("ans").value }),
    });

    const nextButton = data.done
      ? ""
      : '<div style="margin-top:12px"><button id="nextBtn">Next question</button></div>';

    $("fb").innerHTML =
      `<span class="score">Score ${data.score}/5</span><br>${esc(data.feedback)}` +
      nextButton;
    $("fb").classList.remove("hidden");

    if (data.done) {
      // Last question: show the report after a short pause
      setTimeout(() => openReport(interviewId), 1200);
    } else {
      $("nextBtn").onclick = () =>
        askQuestion(data.question, data.number, totalQuestions);
    }
  } catch (error) {
    $("roomErr").textContent = error.message;
  } finally {
    $("ansBtn").disabled = false;
    $("ansBtn").textContent = "Submit answer";
  }
};

/* ---------- 7. Report screen ---------- */

async function openReport(id) {
  try {
    const data = await api("/interviews/" + id);
    show("report");
    $("reportText").textContent = data.report || "Report not ready.";
    $("turns").innerHTML = data.turns
      .map(
        (t) => `
          <div style="margin-bottom:14px">
            <b>${esc(t.q)}</b><br>${esc(t.a)}
            <div class="fb">
              <span class="score">${t.score ?? "-"}/5</span> ${esc(t.feedback)}
            </div>
          </div>`
      )
      .join("");
  } catch (error) {
    $("homeErr").textContent = error.message;
  }
}

$("backBtn").onclick = home;

/* ---------- 8. Start: which screen to show first? ---------- */

if (token) {
  loggedIn();
} else {
  show("auth");
}
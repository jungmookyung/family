/* 정무경의 가상 사무실 v2 — 앱 로직 (3D 지도 · 복지 공간 · 팀별 수익화 과제 보드) */
(function () {
  "use strict";

  var LS_KEY = "mkoffice.v1";
  var DATA = window.OFFICE_DATA || { rooms: [], tabs: [] };

  /* 내장 기본값 — extras.json 을 못 불러와도(또는 아침 업데이트가 6개 방만 써도)
     7개 핀 좌표 · 힐링룸 · 카페·라운지 업그레이드가 항상 유지된다. */
  var BASE_PINS = {
    ceo: { x: 48.5, y: 32.5, label: "대표실", color: "#2F4257" },
    ai: { x: 66.5, y: 34.0, label: "AI 사단", color: "#5E8C61" },
    finance: { x: 32.0, y: 27.5, label: "회계실", color: "#C39A4A" },
    studio: { x: 81.5, y: 47.0, label: "홍보실", color: "#C9785B" },
    pantry: { x: 45.5, y: 64.0, label: "카페", color: "#9A6B45" },
    sales: { x: 21.5, y: 55.0, label: "상담실", color: "#4C6B8A" },
    wellness: { x: 71.5, y: 74.0, label: "힐링룸", color: "#C7848F" }
  };

  var BUILTIN_EXTRAS = {
    version: 2,
    map: {
      image: "./office-v2.webp",
      label: "정무경보험대리점 · 7 ROOMS + AI",
      gallery: "🖼️ 벽면 갤러리 · 미니멀 추상화 큐레이션",
      hint: "핀을 누르면 방 화면이 열립니다 · 메모와 체크는 이 브라우저에만 저장됩니다"
    },
    pins: BASE_PINS,
    roomUpgrades: {
      pantry: { name: "카페·라운지", en: "CAFE & LOUNGE" }
    },
    extraItems: {
      ceo: [
        {
          t: "🖼️ 벽면 갤러리 · 미니멀 추상화 큐레이션",
          d: "차분한 단색 그라디언트와 여백의 점·선 — 큰 그림을 보는 방의 갤러리 무드",
          k: "done"
        }
      ]
    },
    wellness: {
      id: "wellness",
      emoji: "💆",
      name: "힐링룸",
      en: "WELLNESS & GALLERY",
      badges: ["복지 공간 · 스트레칭·마사지·갤러리", "2시간마다 기지개 · 물 1잔 · 퇴근 전 5분"],
      summary: "바쁜 하루 중 잠깐 쉬어 가는 복지 공간. 목·어깨·허리 스트레칭 루틴과 미니멀 갤러리, 마사지 케어 바로가기를 모았습니다.",
      items: [
        {
          t: "목·어깨·등 마사지 유튜브 가이드",
          d: "유튜브 3편 · 스텝별 구간 연동 PWA · 목·어깨·등을 천천히 따라 하기",
          k: "live",
          url: "https://jungmookyung.github.io/family/back-massage/",
          link: "마사지 가이드 열기"
        },
        {
          t: "목·어깨·등 5분 스트레칭 루틴",
          d: "어깨 으쓱 10회 → 목 좌우 10초씩 → 날개뼈 모으기 10회 → 가슴 펴기 10초 → 허리 좌우 비틀기 10초",
          k: "live"
        },
        {
          t: "허리 이완 휴식 타이머",
          d: "2시간마다 알려진 휴식 신호에 맞춰 일어나 5분 쉬기 · 물 1잔 마시기",
          k: "live"
        },
        {
          t: "카페·라운지 커피 브레이크 & 벽면 미니멀 갤러리",
          d: "에스프레소 한 잔과 함께 벽면 추상화 한 점 감상 — 잠깐의 여백",
          k: "done"
        },
        {
          t: "🖼️ 벽면 갤러리 · 미니멀 추상화 큐레이션",
          d: "차분한 단색 그라디언트와 여백의 점·선 · 은은한 간접조명 아래에서 쉬어 가기",
          k: "done"
        }
      ],
      todos: ["2시간마다 기지개·어깨 돌리기", "물 1잔 마시기", "퇴근 전 5분 스트레칭"]
    }
  };

  var DEFAULT_TEAMS = [
    { id: "ceo", name: "대표실", emoji: "🏛️", color: "#2F4257", soft: "#E7EBF1" },
    { id: "sales", name: "상담실", emoji: "🛡️", color: "#4C6B8A", soft: "#E4EBF2" },
    { id: "studio", name: "홍보실", emoji: "🎬", color: "#C9785B", soft: "#F6E4DC" },
    { id: "finance", name: "회계실", emoji: "💰", color: "#C39A4A", soft: "#F6EDD8" },
    { id: "ai", name: "AI 사단", emoji: "🤖", color: "#5E8C61", soft: "#E4EDE0" },
    { id: "wellness", name: "복지", emoji: "💆", color: "#C7848F", soft: "#F6E4E7" }
  ];

  var TABS = [
    { id: "ceo", e: "🏛️", l: "대표실" },
    { id: "sales", e: "🛡️", l: "상담실" },
    { id: "finance", e: "💰", l: "회계실" },
    { id: "studio", e: "🎬", l: "홍보실" },
    { id: "pantry", e: "☕", l: "카페" },
    { id: "ai", e: "🤖", l: "AI 사단" },
    { id: "wellness", e: "💆", l: "힐링룸" }
  ];

  var STATUS_ORDER = ["todo", "doing", "done"];
  var STATUS_META = {
    todo: { label: "대기" },
    doing: { label: "진행중" },
    done: { label: "완료" }
  };
  var STATUS_WEIGHT = { todo: 0, doing: 0.5, done: 1 };

  var EXTRAS = BUILTIN_EXTRAS;
  var dataState = { rawRooms: DATA.rooms || [], rooms: [], snapshotLabel: "", mapLabel: "" };
  var REV = { teams: DEFAULT_TEAMS.slice(), tasks: [], filterTeam: "all", filterStatus: "all" };
  var TEAM_MAP = {};
  var activeRoom = null;
  var currentView = "map";
  var saveTimer = null;
  var toastTimer = null;

  /* ── 저장소 ───────────────────────────── */
  function readStore() {
    try {
      var raw = localStorage.getItem(LS_KEY);
      if (!raw) return { todos: {}, memos: {}, seeded: false, revenueTasks: null };
      var o = JSON.parse(raw);
      return {
        todos: o.todos || {},
        memos: o.memos || {},
        seeded: !!o.seeded,
        revenueTasks: Array.isArray(o.revenueTasks) ? o.revenueTasks : null
      };
    } catch (e) {
      return { todos: {}, memos: {}, seeded: false, revenueTasks: null };
    }
  }
  function writeStore(s) {
    try {
      var out = { todos: s.todos || {}, memos: s.memos || {}, seeded: !!s.seeded };
      if (Array.isArray(s.revenueTasks)) out.revenueTasks = s.revenueTasks;
      localStorage.setItem(LS_KEY, JSON.stringify(out));
    } catch (e) {}
  }
  function uid(prefix) {
    return (prefix || "t") + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
  }
  var store = readStore();

  function revTasks() {
    return Array.isArray(store.revenueTasks) ? store.revenueTasks : [];
  }
  function ensureRevTasks() {
    if (!Array.isArray(store.revenueTasks)) store.revenueTasks = [];
    return store.revenueTasks;
  }

  function roomTodos(id) {
    if (!store.todos[id]) store.todos[id] = [];
    return store.todos[id];
  }

  function escapeHtml(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c];
    });
  }

  function toast(msg) {
    var t = document.getElementById("toast");
    if (!t) return;
    t.textContent = msg;
    t.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.hidden = true; }, 2400);
  }

  /* ── 시계 ─────────────────────────────── */
  var WD = ["일", "월", "화", "수", "목", "금", "토"];
  function tick() {
    var d = new Date();
    var t = document.getElementById("today");
    var n = document.getElementById("now");
    if (t) t.textContent = (d.getMonth() + 1) + "월 " + d.getDate() + "일 (" + WD[d.getDay()] + ")";
    if (n) n.textContent = ("0" + d.getHours()).slice(-2) + ":" + ("0" + d.getMinutes()).slice(-2);
  }

  /* ── 데이터 정규화 (아침 자동 업데이트 호환) ── */
  function fixLabel(label) {
    var l = String(label || "").trim();
    if (!l) l = (EXTRAS.map && EXTRAS.map.label) || "정무경보험대리점 · 7 ROOMS + AI";
    if (l.indexOf("5 ROOMS") > -1) l = l.replace("5 ROOMS", "7 ROOMS");
    if (l.indexOf("6 ROOMS") > -1) l = l.replace("6 ROOMS", "7 ROOMS");
    return l;
  }

  function normalizeRooms(rawRooms) {
    var pins = (EXTRAS && EXTRAS.pins) || BASE_PINS;
    var upgrades = (EXTRAS && EXTRAS.roomUpgrades) || {};
    var extraItems = (EXTRAS && EXTRAS.extraItems) || {};

    var out = (rawRooms || []).map(function (r) {
      var c = {};
      for (var k in r) c[k] = r[k];
      c.items = (r.items || []).slice();
      c.badges = (r.badges || []).slice();
      c.todos = (r.todos || []).slice();

      // 1) 핀 좌표는 항상 최신 기준 좌표로 (구버전 data.json 좌표가 들어와도 무시)
      var p = pins[c.id];
      if (p) c.pin = { x: p.x, y: p.y };

      // 2) 방 이름 업그레이드 (pantry → 카페·라운지)
      var up = upgrades[c.id];
      if (up) {
        if (up.name) c.name = up.name;
        if (up.en) c.en = up.en;
        if (up.emoji) c.emoji = up.emoji;
      }

      // 3) 갤러리 무드 아이템 주입 (중복 방지)
      (extraItems[c.id] || []).forEach(function (it) {
        var exists = c.items.some(function (x) { return x && x.t === it.t; });
        if (!exists) c.items.push(it);
      });
      return c;
    });

    // 4) 힐링룸(wellness) 보장 — 아침 업데이트가 6개 방만 써도 항상 복원
    var w = EXTRAS && EXTRAS.wellness;
    if (w) {
      var found = false;
      for (var i = 0; i < out.length; i++) {
        if (out[i].id === w.id) { found = true; break; }
      }
      if (!found) {
        var wc = JSON.parse(JSON.stringify(w));
        wc.pin = pins[w.id] ? { x: pins[w.id].x, y: pins[w.id].y } : wc.pin;
        out.push(wc);
      }
    }
    return out;
  }

  function applyExtrasToStaticUI() {
    var m = (EXTRAS && EXTRAS.map) || {};
    var img = document.getElementById("map-img");
    if (img && m.image) img.setAttribute("src", m.image);
    var gal = document.getElementById("map-gallery");
    if (gal && m.gallery) gal.textContent = m.gallery;
    var hint = document.getElementById("map-hint");
    if (hint && m.hint) hint.textContent = m.hint;
  }

  /* ── 핀 렌더 ──────────────────────────── */
  function pinMeta(roomId) {
    var pins = (EXTRAS && EXTRAS.pins) || BASE_PINS;
    return pins[roomId] || null;
  }

  function renderPins() {
    var stage = document.getElementById("stage");
    if (!stage) return;
    stage.querySelectorAll(".pin").forEach(function (p) { p.remove(); });
    dataState.rooms.forEach(function (room, i) {
      if (!room.pin) return;
      var meta = pinMeta(room.id);
      var b = document.createElement("button");
      b.type = "button";
      b.className = "pin";
      b.dataset.room = room.id;
      b.style.left = room.pin.x + "%";
      b.style.top = room.pin.y + "%";
      b.style.setProperty("--pd", (meta && meta.color) || "#C9785B");
      b.style.animationDelay = (0.05 * i + 0.1) + "s";
      b.setAttribute("aria-label", room.name + " 열기");
      b.innerHTML = '<span class="pin-dot" aria-hidden="true"></span><span class="pin-label">' +
        escapeHtml((meta && meta.label) || room.name) + "</span>";
      b.addEventListener("click", function () { openRoom(room.id); });
      stage.appendChild(b);
    });
  }

  /* ── 오늘의 방 목록 ────────────────────── */
  function renderQuick() {
    var row = document.getElementById("quick-row");
    if (!row) return;
    row.innerHTML = "";
    dataState.rooms.forEach(function (room) {
      var first = (room.items && room.items[0]) || {};
      var meta = pinMeta(room.id);
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "qrow";
      btn.dataset.room = room.id;
      btn.style.setProperty("--qc", (meta && meta.color) || "#DCC9A8");
      btn.innerHTML =
        '<span class="qe">' + room.emoji + "</span>" +
        '<span class="qt"><span class="qn">' + escapeHtml(room.name) + "</span>" +
        '<span class="qd">' + escapeHtml(first.t || room.summary || "") + "</span></span>" +
        '<span class="qa">›</span>';
      btn.addEventListener("click", function () { openRoom(room.id); });
      row.appendChild(btn);
    });
    var qs = document.getElementById("quick-sub");
    if (qs) qs.textContent = dataState.rooms.length + "개 방 · 눌러서 들어가기";
  }

  /* ── 방 시트 ──────────────────────────── */
  function findRoom(id) {
    for (var i = 0; i < dataState.rooms.length; i++) {
      if (dataState.rooms[i].id === id) return dataState.rooms[i];
    }
    return null;
  }

  function renderRoom(room) {
    document.getElementById("room-emoji").textContent = room.emoji;
    document.getElementById("room-name").textContent = room.name;
    document.getElementById("room-en").textContent = room.en || "";
    document.getElementById("room-summary").textContent = room.summary || "";

    var bw = document.getElementById("room-badges");
    bw.innerHTML = "";
    (room.badges || []).forEach(function (b, i) {
      var s = document.createElement("span");
      s.className = "badge " + (i === 0 ? "live" : i === 1 ? "ok" : "");
      s.textContent = b;
      bw.appendChild(s);
    });

    var list = document.getElementById("room-items");
    list.innerHTML = "";
    (room.items || []).forEach(function (it) {
      var li = document.createElement("li");
      li.className = "item k-" + (it.k || "live");
      var html = '<span class="dot" aria-hidden="true"></span><div class="item-body">' +
        '<div class="item-t">' + escapeHtml(it.t) + "</div>" +
        (it.d ? '<div class="item-d">' + escapeHtml(it.d) + "</div>" : "");
      if (it.url) {
        html += '<a class="item-link" href="' + escapeHtml(it.url) + '" target="_blank" rel="noopener">' +
          escapeHtml(it.link || it.url) + " ↗</a>";
      }
      html += "</div>";
      li.innerHTML = html;
      list.appendChild(li);
    });

    var ta = document.getElementById("room-memo");
    ta.value = store.memos[room.id] || "";
    var note = document.getElementById("save-note");
    if (note) note.textContent = "이 브라우저에 자동 저장됩니다";
    renderTodos(room.id);
  }

  function renderTodos(id) {
    var ul = document.getElementById("room-todos");
    var arr = roomTodos(id);
    ul.innerHTML = "";
    if (!arr.length) {
      var li = document.createElement("li");
      li.className = "todo empty";
      li.style.justifyContent = "center";
      li.style.color = "#A99A86";
      li.style.fontSize = "11px";
      li.textContent = "할 일을 적어 두면 여기에 쌓입니다";
      ul.appendChild(li);
    }
    arr.forEach(function (t) {
      var li = document.createElement("li");
      li.className = "todo" + (t.done ? " done" : "");
      li.innerHTML =
        '<label class="box" aria-hidden="true">' + (t.done ? "✓" : "") + "</label>" +
        '<span class="txt">' + escapeHtml(t.text) + "</span>" +
        '<button type="button" class="del" aria-label="삭제">✕</button>';
      li.querySelector(".box").addEventListener("click", function (ev) {
        ev.preventDefault();
        t.done = !t.done;
        writeStore(store);
        renderTodos(id);
      });
      li.querySelector(".txt").addEventListener("click", function () {
        t.done = !t.done;
        writeStore(store);
        renderTodos(id);
      });
      li.querySelector(".del").addEventListener("click", function () {
        var a = roomTodos(id);
        var i = a.indexOf(t);
        if (i > -1) a.splice(i, 1);
        writeStore(store);
        renderTodos(id);
      });
      ul.appendChild(li);
    });
    updateCount(id);
  }

  function updateCount(id) {
    var el = document.getElementById("todo-count");
    if (!el) return;
    var a = roomTodos(id);
    var left = a.filter(function (t) { return !t.done; }).length;
    el.textContent = a.length ? "· " + left + "/" + a.length + " 남음" : "";
  }

  function openRoom(id) {
    var room = findRoom(id);
    if (!room) return;
    activeRoom = id;
    renderRoom(room);
    var ov = document.getElementById("room-overlay");
    ov.hidden = false;
    document.body.style.overflow = "hidden";
    document.querySelectorAll(".tab").forEach(function (t) {
      t.classList.toggle("is-active", t.dataset.room === id);
    });
    document.querySelectorAll(".pin").forEach(function (p) {
      p.classList.toggle("is-active", p.dataset.room === id);
    });
    var body = document.getElementById("room-body");
    if (body) body.scrollTop = 0;
  }

  function closeRoom() {
    document.getElementById("room-overlay").hidden = true;
    if (document.getElementById("backup-overlay").hidden) document.body.style.overflow = "";
    activeRoom = null;
    document.querySelectorAll(".tab").forEach(function (t) { t.classList.remove("is-active"); });
    document.querySelectorAll(".pin").forEach(function (p) { p.classList.remove("is-active"); });
  }

  /* ── 뷰 전환 ──────────────────────────── */
  function setView(view) {
    currentView = view === "revenue" ? "revenue" : "map";
    document.getElementById("view-map").hidden = currentView !== "map";
    document.getElementById("view-revenue").hidden = currentView !== "revenue";
    document.querySelectorAll(".viewtab").forEach(function (b) {
      var on = b.dataset.view === currentView;
      b.classList.toggle("is-active", on);
      b.setAttribute("aria-selected", on ? "true" : "false");
    });
    try {
      if (currentView === "revenue") history.replaceState(null, "", "#revenue");
      else history.replaceState(null, "", location.pathname + location.search);
    } catch (e) {}
    if (currentView === "revenue") renderRevenue();
    window.scrollTo(0, 0);
  }

  /* ── 수익화 보드 ──────────────────────── */
  function buildTeamMap() {
    TEAM_MAP = {};
    (REV.teams || []).forEach(function (t) { TEAM_MAP[t.id] = t; });
  }
  function teamInfo(id) {
    return TEAM_MAP[id] || { id: id, name: id || "기타", emoji: "📌", color: "#8A7A66", soft: "#F1EADD" };
  }
  function normalizeTask(t) {
    return {
      id: (t && t.id) || uid("r"),
      team: (t && t.team) || "ceo",
      title: String((t && t.title) || "").slice(0, 160),
      goal: String((t && t.goal) || "").slice(0, 240),
      status: t && STATUS_META[t.status] ? t.status : "todo",
      amount: String((t && t.amount) || "").slice(0, 120),
      link: String((t && t.link) || "").slice(0, 400)
    };
  }

  function taskCounts(tasks) {
    var c = { total: tasks.length, todo: 0, doing: 0, done: 0 };
    tasks.forEach(function (t) {
      if (STATUS_META[t.status]) c[t.status]++;
    });
    return c;
  }
  function progressPct(tasks) {
    if (!tasks.length) return 0;
    var sum = 0;
    tasks.forEach(function (t) { sum += STATUS_WEIGHT[t.status] || 0; });
    return Math.round((sum / tasks.length) * 100);
  }

  function fillTeamSelect() {
    var sel = document.getElementById("task-team");
    if (!sel) return;
    sel.innerHTML = "";
    (REV.teams || []).forEach(function (t) {
      var o = document.createElement("option");
      o.value = t.id;
      o.textContent = t.emoji + " " + t.name;
      sel.appendChild(o);
    });
  }

  function setupRevenue(rev) {
    if (rev && Array.isArray(rev.teams) && rev.teams.length) REV.teams = rev.teams.slice();
    buildTeamMap();
    fillTeamSelect();
    if (!Array.isArray(store.revenueTasks)) {
      if (rev && Array.isArray(rev.tasks)) {
        store.revenueTasks = rev.tasks.map(normalizeTask);
        writeStore(store);
      }
    } else {
      store.revenueTasks = store.revenueTasks.map(normalizeTask);
    }
    renderRevenue();
  }

  function renderSummary() {
    var tasks = revTasks();
    var c = taskCounts(tasks);
    var pct = progressPct(tasks);
    var set = function (id, val) { var el = document.getElementById(id); if (el) el.textContent = val; };
    set("rs-count", c.total + "개");
    set("rs-pct", pct + "%");
    var fill = document.getElementById("rs-fill");
    if (fill) fill.style.width = pct + "%";
    var mini = document.getElementById("rs-mini");
    if (mini) {
      mini.innerHTML =
        '<span class="rs-pill">진행중<b>' + c.doing + "</b></span>" +
        '<span class="rs-pill">완료<b>' + c.done + "</b></span>" +
        '<span class="rs-pill">대기<b>' + c.todo + "</b></span>";
    }
    var desc = document.getElementById("rs-desc");
    if (desc) {
      if (!tasks.length) desc.textContent = "오늘부터 팀장들에게 수익화 과제를 하나씩 던져 보세요.";
      else {
        var doing = null, todo = null;
        tasks.forEach(function (t) {
          if (!doing && t.status === "doing") doing = t;
          if (!todo && t.status === "todo") todo = t;
        });
        var pick = doing || todo;
        if (pick) desc.textContent = (doing ? "지금 진행중 · " : "다음 차례 · ") + pick.title;
        else desc.textContent = "모든 과제 완료 🎉 다음 과제를 던져 보세요.";
      }
    }
    var badge = document.getElementById("rev-tab-badge");
    if (badge) badge.textContent = c.total;
  }

  function renderChips(tasks) {
    var row = document.getElementById("team-chips");
    if (!row) return;
    row.innerHTML = "";
    var mk = function (id, label, count, color, emoji) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "chip" + (REV.filterTeam === id ? " is-active" : "");
      b.dataset.team = id;
      b.setAttribute("aria-pressed", REV.filterTeam === id ? "true" : "false");
      var dot = color ? '<span class="cdots" style="--cc:' + color + '"></span>' : "";
      b.innerHTML = dot + escapeHtml((emoji ? emoji + " " : "") + label) + '<span class="cnt">' + count + "</span>";
      b.addEventListener("click", function () {
        REV.filterTeam = id;
        renderRevenue();
      });
      row.appendChild(b);
    };
    mk("all", "전체", tasks.length, null, "");
    (REV.teams || []).forEach(function (t) {
      var n = tasks.filter(function (x) { return x.team === t.id; }).length;
      mk(t.id, t.name, n, t.color, t.emoji);
    });
  }

  function renderStatusTabs(tasks) {
    var wrap = document.getElementById("status-tabs");
    if (!wrap) return;
    wrap.innerHTML = "";
    var c = taskCounts(tasks);
    var items = [
      { id: "all", label: "전체", count: c.total },
      { id: "todo", label: "대기", count: c.todo },
      { id: "doing", label: "진행중", count: c.doing },
      { id: "done", label: "완료", count: c.done }
    ];
    items.forEach(function (it) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "stab" + (REV.filterStatus === it.id ? " is-active" : "");
      b.dataset.status = it.id;
      b.setAttribute("aria-pressed", REV.filterStatus === it.id ? "true" : "false");
      b.innerHTML = it.label + '<span class="cnt">' + it.count + "</span>";
      b.addEventListener("click", function () {
        REV.filterStatus = it.id;
        renderRevenue();
      });
      wrap.appendChild(b);
    });
  }

  function buildTaskCard(t) {
    var team = teamInfo(t.team);
    var st = STATUS_META[t.status] || STATUS_META.todo;
    var el = document.createElement("article");
    el.className = "task-card is-" + t.status;
    el.dataset.id = t.id;
    el.dataset.team = t.team;
    el.dataset.status = t.status;
    el.style.setProperty("--tc", team.color);
    el.style.setProperty("--ts", team.soft);

    el.innerHTML =
      '<div class="tc-top">' +
        '<span class="team-badge">' + team.emoji + " " + escapeHtml(team.name) + "</span>" +
        '<button type="button" class="tc-del" aria-label="과제 삭제" title="삭제">✕</button>' +
      "</div>" +
      '<h3 class="tc-title">' + escapeHtml(t.title) + "</h3>" +
      (t.goal ? '<p class="tc-goal">' + escapeHtml(t.goal) + "</p>" : "") +
      (t.link ? '<a class="tc-link" href="' + escapeHtml(t.link) + '" target="_blank" rel="noopener">🔗 링크 열기 ↗</a>' : "") +
      '<div class="tc-foot">' +
        '<button type="button" class="status-badge ' + t.status + '" aria-label="상태 변경 — ' + st.label + '" title="눌러서 상태 변경 (대기 → 진행중 → 완료)">' +
          '<span class="bcdot" aria-hidden="true"></span>' + st.label + '<span class="cyc" aria-hidden="true">↻</span>' +
        "</button>" +
        '<span class="tc-hint">눌러서 상태 변경</span>' +
      "</div>" +
      '<label class="tc-amount"><span class="won">₩</span>' +
        '<input type="text" maxlength="80" placeholder="이번 달 목표 수익·절감 메모 (선택)" aria-label="이번 달 목표 수익·절감 메모" value="' + escapeHtml(t.amount || "") + '" />' +
      "</label>";

    el.querySelector(".status-badge").addEventListener("click", function () {
      var idx = STATUS_ORDER.indexOf(t.status);
      t.status = STATUS_ORDER[(idx + 1) % STATUS_ORDER.length];
      writeStore(store);
      renderRevenue();
      toast(team.name + " · " + STATUS_META[t.status].label + (t.status === "done" ? " 🎉" : ""));
    });

    el.querySelector(".tc-del").addEventListener("click", function () {
      if (!window.confirm("이 과제를 삭제할까요?\n「" + t.title + "」")) return;
      var list = revTasks();
      var i = list.indexOf(t);
      if (i > -1) list.splice(i, 1);
      writeStore(store);
      renderRevenue();
      toast("과제를 삭제했습니다");
    });

    var amt = el.querySelector(".tc-amount input");
    var amtTimer = null;
    amt.addEventListener("input", function () {
      t.amount = amt.value;
      clearTimeout(amtTimer);
      amtTimer = setTimeout(function () { writeStore(store); }, 250);
    });
    amt.addEventListener("blur", function () { writeStore(store); });

    return el;
  }

  function renderRevenue() {
    if (!TEAM_MAP || !Object.keys(TEAM_MAP).length) {
      REV.teams = REV.teams || DEFAULT_TEAMS;
      buildTeamMap();
    }
    var tasks = revTasks();
    var c = taskCounts(tasks);
    var pct = progressPct(tasks);
    var set = function (id, val) { var el = document.getElementById(id); if (el) el.textContent = val; };

    set("stat-total", c.total);
    set("stat-todo", c.todo);
    set("stat-doing", c.doing);
    set("stat-done", c.done);
    set("rev-progress-pct", pct + "%");
    var fill = document.getElementById("rev-progress-fill");
    if (fill) fill.style.width = pct + "%";

    renderSummary();
    renderChips(tasks);
    renderStatusTabs(tasks);

    var grid = document.getElementById("task-grid");
    if (!grid) return;
    grid.innerHTML = "";

    var order = { doing: 0, todo: 1, done: 2 };
    var list = tasks.filter(function (t) {
      return (REV.filterTeam === "all" || t.team === REV.filterTeam) &&
        (REV.filterStatus === "all" || t.status === REV.filterStatus);
    }).sort(function (a, b) {
      var oa = order[a.status] == null ? 9 : order[a.status];
      var ob = order[b.status] == null ? 9 : order[b.status];
      return oa - ob;
    });

    if (!list.length) {
      var emp = document.createElement("div");
      emp.className = "empty-state";
      if (!tasks.length) {
        emp.innerHTML = "<strong>아직 던진 과제가 없습니다</strong>「＋ 새 과제 던지기」로 첫 수익화 과제를 팀에 던져 보세요.";
      } else {
        emp.innerHTML = "<strong>이 조건에 맞는 과제가 없습니다</strong>다른 팀이나 상태 필터를 눌러 보세요.";
      }
      grid.appendChild(emp);
      return;
    }
    list.forEach(function (t) { grid.appendChild(buildTaskCard(t)); });
  }

  /* ── 새 과제 폼 ───────────────────────── */
  function openTaskForm(open) {
    var form = document.getElementById("task-form");
    if (!form) return;
    form.hidden = !open;
    if (open) {
      fillTeamSelect();
      if (REV.filterTeam !== "all") document.getElementById("task-team").value = REV.filterTeam;
      setTimeout(function () {
        var ti = document.getElementById("task-title");
        if (ti) ti.focus();
      }, 30);
      form.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }
  }

  function bindTaskForm() {
    var form = document.getElementById("task-form");
    if (!form) return;
    document.getElementById("btn-add-task").addEventListener("click", function () {
      openTaskForm(document.getElementById("task-form").hidden);
    });
    document.getElementById("btn-cancel-task").addEventListener("click", function () { openTaskForm(false); });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var teamSel = document.getElementById("task-team");
      var titleEl = document.getElementById("task-title");
      var goalEl = document.getElementById("task-goal");
      var title = titleEl.value.trim();
      if (!title) { titleEl.focus(); return; }
      var task = normalizeTask({
        id: uid("rv-"),
        team: teamSel.value || "ceo",
        title: title,
        goal: goalEl.value.trim(),
        status: "todo",
        amount: "",
        link: ""
      });
      ensureRevTasks().push(task);
      writeStore(store);
      REV.filterTeam = "all";
      REV.filterStatus = "all";
      titleEl.value = "";
      goalEl.value = "";
      openTaskForm(false);
      renderRevenue();
      var team = teamInfo(task.team);
      toast("🚀 " + team.name + "에 과제를 던졌습니다");
    });
  }

  /* ── 백업 ─────────────────────────────── */
  function stats() {
    var memos = Object.keys(store.memos).filter(function (k) { return (store.memos[k] || "").trim(); }).length;
    var todos = 0;
    Object.keys(store.todos).forEach(function (k) { todos += (store.todos[k] || []).length; });
    return { memos: memos, todos: todos, tasks: revTasks().length };
  }
  function refreshStat() {
    var s = stats();
    var el = document.getElementById("backup-stat");
    if (el) el.textContent = "저장된 메모 " + s.memos + "개 · 체크 항목 " + s.todos + "개 · 수익화 과제 " + s.tasks + "개";
  }
  function exportJson() {
    var payload = {
      app: "jungmookyung-virtual-office",
      version: 2,
      exportedAt: new Date().toISOString(),
      todos: store.todos,
      memos: store.memos,
      revenueTasks: revTasks().map(function (t) { return normalizeTask(t); })
    };
    var blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
    var a = document.createElement("a");
    var d = new Date();
    var stamp = d.getFullYear() + ("0" + (d.getMonth() + 1)).slice(-2) + ("0" + d.getDate()).slice(-2);
    a.href = URL.createObjectURL(blob);
    a.download = "가상사무실-백업-" + stamp + ".json";
    document.body.appendChild(a);
    a.click();
    setTimeout(function () {
      URL.revokeObjectURL(a.href);
      a.remove();
    }, 1500);
    setMsg("내려받았습니다. 파일은 휴대폰 다운로드 폴더에 있습니다.", "ok");
  }
  function importJson(file) {
    var reader = new FileReader();
    reader.onload = function () {
      try {
        var o = JSON.parse(String(reader.result));
        if (!o || typeof o !== "object") throw new Error("bad");
        var todos = o.todos && typeof o.todos === "object" ? o.todos : {};
        var memos = o.memos && typeof o.memos === "object" ? o.memos : {};
        var hasRev = Array.isArray(o.revenueTasks);
        store.todos = todos;
        store.memos = memos;
        if (hasRev) store.revenueTasks = o.revenueTasks.map(normalizeTask);
        store.seeded = true;
        writeStore(store);
        refreshStat();
        renderRevenue();
        if (activeRoom) renderRoom(findRoom(activeRoom));
        if (hasRev) setMsg("불러왔습니다. 메모·체크·수익화 과제가 복원되었습니다.", "ok");
        else setMsg("불러왔습니다. 메모와 체크가 복원되었습니다. (구버전 백업 — 수익화 과제는 그대로 유지)", "ok");
      } catch (e) {
        setMsg("이 파일은 읽을 수 없습니다. 백업 JSON인지 확인해 주세요.", "err");
      }
    };
    reader.readAsText(file);
  }
  function setMsg(text, cls) {
    var el = document.getElementById("backup-msg");
    if (!el) return;
    el.textContent = text;
    el.className = "modal-note" + (cls ? " " + cls : "");
  }

  /* ── 초기화 ───────────────────────────── */
  function seedTodos() {
    var changed = false;
    dataState.rooms.forEach(function (room) {
      if (!store.todos[room.id]) {
        store.todos[room.id] = (room.todos || []).map(function (t) {
          return { id: uid(), text: t, done: false };
        });
        changed = true;
      }
    });
    if (!store.seeded) { store.seeded = true; changed = true; }
    if (changed) writeStore(store);
  }

  function buildTabbar() {
    var nav = document.getElementById("tabbar");
    if (!nav) return;
    nav.innerHTML = "";
    TABS.forEach(function (t) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "tab";
      b.dataset.room = t.id;
      b.innerHTML = '<span class="e">' + t.e + '</span><span class="l">' + escapeHtml(t.l) + "</span>";
      b.addEventListener("click", function () { openRoom(t.id); });
      nav.appendChild(b);
    });
  }

  function bind() {
    document.getElementById("room-close").addEventListener("click", closeRoom);
    document.getElementById("room-overlay").addEventListener("click", function (e) {
      if (e.target === this) closeRoom();
    });

    document.querySelectorAll(".viewtab").forEach(function (b) {
      b.addEventListener("click", function () { setView(b.dataset.view); });
    });
    var openBoard = document.getElementById("btn-open-board");
    if (openBoard) openBoard.addEventListener("click", function () { setView("revenue"); });

    document.getElementById("todo-form").addEventListener("submit", function (e) {
      e.preventDefault();
      var input = document.getElementById("todo-input");
      var v = input.value.trim();
      if (!v || !activeRoom) return;
      roomTodos(activeRoom).push({ id: uid(), text: v, done: false });
      writeStore(store);
      input.value = "";
      renderTodos(activeRoom);
    });

    var memo = document.getElementById("room-memo");
    var note = document.getElementById("save-note");
    memo.addEventListener("input", function () {
      if (!activeRoom) return;
      store.memos[activeRoom] = memo.value;
      note.textContent = "저장 중…";
      clearTimeout(saveTimer);
      saveTimer = setTimeout(function () {
        writeStore(store);
        note.textContent = "저장했습니다 · 이 기기에만 남습니다";
      }, 320);
    });

    document.getElementById("btn-backup").addEventListener("click", function () {
      refreshStat();
      setMsg("", "");
      document.getElementById("backup-overlay").hidden = false;
      document.body.style.overflow = "hidden";
    });
    document.getElementById("backup-close").addEventListener("click", function () {
      document.getElementById("backup-overlay").hidden = true;
      if (document.getElementById("room-overlay").hidden) document.body.style.overflow = "";
    });
    document.getElementById("backup-overlay").addEventListener("click", function (e) {
      if (e.target === this) {
        this.hidden = true;
        if (document.getElementById("room-overlay").hidden) document.body.style.overflow = "";
      }
    });
    document.getElementById("btn-export").addEventListener("click", exportJson);
    document.getElementById("btn-import").addEventListener("click", function () {
      document.getElementById("file-input").click();
    });
    document.getElementById("file-input").addEventListener("change", function (e) {
      if (e.target.files && e.target.files[0]) importJson(e.target.files[0]);
      e.target.value = "";
    });

    document.addEventListener("keydown", function (e) {
      if (e.key !== "Escape") return;
      if (!document.getElementById("backup-overlay").hidden) {
        document.getElementById("backup-overlay").hidden = true;
        if (document.getElementById("room-overlay").hidden) document.body.style.overflow = "";
      } else if (!document.getElementById("room-overlay").hidden) {
        closeRoom();
      }
    });

    bindTaskForm();
  }

  function fmtSnap(s) {
    if (!s) return "";
    var m = /^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}:\d{2})/.exec(String(s));
    return m ? (+m[2]) + "/" + (+m[3]) + " " + m[4] : String(s);
  }

  function paint() {
    renderPins();
    renderQuick();
    var snap = document.getElementById("snap");
    if (snap && dataState.snapshotLabel) snap.textContent = dataState.snapshotLabel;
    var mt = document.getElementById("map-title");
    if (mt && dataState.mapLabel) mt.textContent = dataState.mapLabel;
  }

  function fetchJson(url) {
    return fetch(url, { cache: "no-cache" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .catch(function () { return null; });
  }

  function boot() {
    tick();
    setInterval(tick, 15000);

    dataState.snapshotLabel = fmtSnap(DATA.snapshot);
    dataState.mapLabel = fixLabel(DATA.mapLabel || "");
    dataState.rooms = normalizeRooms(dataState.rawRooms);

    buildTeamMap();
    fillTeamSelect();
    buildTabbar();
    applyExtrasToStaticUI();
    seedTodos();
    paint();
    bind();
    renderRevenue();
    setView(location.hash === "#revenue" ? "revenue" : "map");

    // 1) extras.json → 2) data.json → 3) revenue.json (하나라도 실패하면 내장/이전 값 유지)
    fetchJson("./extras.json").then(function (ex) {
      if (ex && ex.pins) EXTRAS = ex;
      applyExtrasToStaticUI();
      dataState.rooms = normalizeRooms(dataState.rawRooms);
      paint();
      return fetchJson("./data.json");
    }).then(function (json) {
      if (json && json.rooms) {
        dataState.rawRooms = json.rooms;
        dataState.snapshotLabel = fmtSnap(json.snapshot);
        dataState.mapLabel = fixLabel(json.mapLabel || "");
        dataState.rooms = normalizeRooms(json.rooms);
        seedTodos();
        paint();
      }
      return fetchJson("./revenue.json");
    }).then(function (rev) {
      setupRevenue(rev);
    });

    if ("serviceWorker" in navigator) {
      window.addEventListener("load", function () {
        navigator.serviceWorker.register("./sw.js").catch(function () {});
      });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();

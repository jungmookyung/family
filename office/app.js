/* 정무경의 가상 사무실 — 앱 로직 */
(function () {
  "use strict";

  var LS_KEY = "mkoffice.v1";
  var DATA = window.OFFICE_DATA || { rooms: [], tabs: [] };
  var dataState = { rooms: DATA.rooms || [] };
  var activeRoom = null;
  var saveTimer = null;

  /* ── 저장소 ───────────────────────────── */
  function readStore() {
    try {
      var raw = localStorage.getItem(LS_KEY);
      if (!raw) return { todos: {}, memos: {}, seeded: false };
      var o = JSON.parse(raw);
      return {
        todos: o.todos || {},
        memos: o.memos || {},
        seeded: !!o.seeded
      };
    } catch (e) {
      return { todos: {}, memos: {}, seeded: false };
    }
  }
  function writeStore(s) {
    try { localStorage.setItem(LS_KEY, JSON.stringify(s)); } catch (e) {}
  }
  function uid() {
    return "t" + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
  }
  var store = readStore();

  function roomTodos(id) {
    if (!store.todos[id]) {
      store.todos[id] = [];
    }
    return store.todos[id];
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

  /* ── 핀 렌더 ──────────────────────────── */
  function renderPins() {
    var stage = document.getElementById("stage");
    if (!stage) return;
    stage.querySelectorAll(".pin").forEach(function (p) { p.remove(); });
    dataState.rooms.forEach(function (room, i) {
      if (!room.pin) return;
      var b = document.createElement("button");
      b.type = "button";
      b.className = "pin";
      b.dataset.room = room.id;
      b.style.left = room.pin.x + "%";
      b.style.top = room.pin.y + "%";
      b.style.animationDelay = (0.06 * i + 0.1) + "s";
      b.setAttribute("aria-label", room.name + " 열기");
      b.innerHTML = '<span class="e">' + room.emoji + "</span>" + room.name;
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
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "qrow";
      btn.dataset.room = room.id;
      btn.innerHTML =
        '<span class="qe">' + room.emoji + "</span>" +
        '<span class="qt"><span class="qn">' + room.name + "</span>" +
        '<span class="qd">' + (first.t || room.summary || "") + "</span></span>" +
        '<span class="qa">›</span>';
      btn.addEventListener("click", function () { openRoom(room.id); });
      row.appendChild(btn);
    });
  }

  /* ── 방 시트 ──────────────────────────── */
  function findRoom(id) {
    for (var i = 0; i < dataState.rooms.length; i++) {
      if (dataState.rooms[i].id === id) return dataState.rooms[i];
    }
    return null;
  }

  function badgeClass(k) {
    if (k === "done" || k === "ok") return "ok";
    if (k === "wait" || k === "soon") return "warn";
    if (k === "live" || k === "alert" || k === "today") return "live";
    return "";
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
        '<div class="item-t">' + it.t + "</div>" +
        (it.d ? '<div class="item-d">' + it.d + "</div>" : "");
      if (it.url) {
        html += '<a class="item-link" href="' + it.url + '" target="_blank" rel="noopener">' +
          (it.link || it.url) + " ↗</a>";
      }
      html += "</div>";
      li.innerHTML = html;
      list.appendChild(li);
    });

    var ta = document.getElementById("room-memo");
    ta.value = store.memos[room.id] || "";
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
        updateCount(id);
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
    var a = roomTodos(id);
    var left = a.filter(function (t) { return !t.done; }).length;
    el.textContent = a.length ? "· " + left + "/" + a.length + " 남음" : "";
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c];
    });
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
    document.body.style.overflow = "";
    activeRoom = null;
    document.querySelectorAll(".tab").forEach(function (t) { t.classList.remove("is-active"); });
    document.querySelectorAll(".pin").forEach(function (p) { p.classList.remove("is-active"); });
  }

  /* ── 백업 ─────────────────────────────── */
  function stats() {
    var memos = Object.keys(store.memos).filter(function (k) { return (store.memos[k] || "").trim(); }).length;
    var todos = 0;
    Object.keys(store.todos).forEach(function (k) { todos += store.todos[k].length; });
    return { memos: memos, todos: todos };
  }
  function refreshStat() {
    var s = stats();
    var el = document.getElementById("backup-stat");
    if (el) el.textContent = "저장된 메모 " + s.memos + "개 · 체크 항목 " + s.todos + "개";
  }
  function exportJson() {
    var payload = {
      app: "jungmookyung-virtual-office",
      version: 1,
      exportedAt: new Date().toISOString(),
      todos: store.todos,
      memos: store.memos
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
        store.todos = todos;
        store.memos = memos;
        store.seeded = true;
        writeStore(store);
        refreshStat();
        if (activeRoom) {
          renderRoom(findRoom(activeRoom));
        }
        setMsg("불러왔습니다. 메모와 체크가 복원되었습니다.", "ok");
      } catch (e) {
        setMsg("이 파일은 읽을 수 없습니다. 백업 JSON인지 확인해 주세요.", "err");
      }
    };
    reader.readAsText(file);
  }
  function setMsg(text, cls) {
    var el = document.getElementById("backup-msg");
    el.textContent = text;
    el.className = "modal-note" + (cls ? " " + cls : "");
  }

  /* ── 초기화 ───────────────────────────── */
  function seedTodos() {
    if (store.seeded) return;
    dataState.rooms.forEach(function (room) {
      if (!store.todos[room.id]) {
        store.todos[room.id] = (room.todos || []).map(function (t) {
          return { id: uid(), text: t, done: false };
        });
      }
    });
    store.seeded = true;
    writeStore(store);
  }

  function bind() {
    document.getElementById("room-close").addEventListener("click", closeRoom);
    document.getElementById("room-overlay").addEventListener("click", function (e) {
      if (e.target === this) closeRoom();
    });
    document.querySelectorAll(".tab").forEach(function (t) {
      t.addEventListener("click", function () { openRoom(t.dataset.room); });
    });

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
    });
    document.getElementById("backup-close").addEventListener("click", function () {
      document.getElementById("backup-overlay").hidden = true;
    });
    document.getElementById("backup-overlay").addEventListener("click", function (e) {
      if (e.target === this) this.hidden = true;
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
      } else if (!document.getElementById("room-overlay").hidden) {
        closeRoom();
      }
    });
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

  function boot() {
    tick();
    setInterval(tick, 15000);
    dataState.snapshotLabel = fmtSnap(DATA.snapshot);
    seedTodos();
    paint();
    bind();

    // data.json 이 있으면 최신 데이터로 교체 (없거나 실패하면 내장 데이터 유지)
    fetch("./data.json", { cache: "no-cache" })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (json) {
        if (!json || !json.rooms) return;
        dataState.rooms = json.rooms;
        dataState.snapshotLabel = fmtSnap(json.snapshot);
        dataState.mapLabel = json.mapLabel || "";
        seedTodos();
        paint();
      })
      .catch(function () {});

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

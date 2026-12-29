(() => {
  "use strict";

  // ── Shared helpers ──────────────────────────────────────────────────────────
  function fitCanvas(canvas) {
    const rect = canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(1, Math.floor(rect.width));
    const h = Math.max(1, Math.floor(rect.height));
    if (canvas.width !== Math.floor(w * dpr) || canvas.height !== Math.floor(h * dpr)) {
      canvas.width = Math.floor(w * dpr);
      canvas.height = Math.floor(h * dpr);
    }
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx, w, h };
  }

  let activeTab = "shape3d";
  const tabHooks = {};

  document.querySelectorAll(".tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.tab;
      activeTab = target;
      document.querySelectorAll(".tab").forEach((t) => {
        const isAct = t === btn;
        t.classList.toggle("active", isAct);
        t.setAttribute("aria-selected", String(isAct));
      });
      document.querySelectorAll(".panel").forEach((p) => {
        p.classList.toggle("active", p.id === `panel-${target}`);
      });
      if (tabHooks[target]) tabHooks[target]();
    });
  });

  // Safe recursive-descent math parser (supports implicit multiplication)
  function compileMath(raw) {
    const src = raw.replace(/\s+/g, "").replace(/π/g, "pi").replace(/−/g, "-");
    if (!src) throw new Error("Empty expression");

    const tokens = [];
    for (let i = 0; i < src.length; ) {
      const ch = src[i];
      if ((ch >= "0" && ch <= "9") || ch === ".") {
        let j = i;
        while (j < src.length && ((src[j] >= "0" && src[j] <= "9") || src[j] === ".")) j++;
        const num = Number(src.slice(i, j));
        if (!Number.isFinite(num)) throw new Error(`Bad number near "${src.slice(i, j)}"`);
        tokens.push({ t: "num", v: num });
        i = j;
      } else if ((ch >= "a" && ch <= "z") || (ch >= "A" && ch <= "Z")) {
        let j = i;
        while (j < src.length && ((src[j] >= "a" && src[j] <= "z") || (src[j] >= "A" && src[j] <= "Z"))) j++;
        tokens.push({ t: "id", v: src.slice(i, j).toLowerCase() });
        i = j;
      } else if ("+-*/^(),".includes(ch)) {
        tokens.push({ t: "op", v: ch });
        i++;
      } else {
        throw new Error(`Unexpected character "${ch}"`);
      }
    }

    // Insert implicit multiplication tokens (e.g., 2x, 3sin(x), x(x+1), (a)(b))
    const expanded = [];
    const funcs = new Set([
      "sin", "cos", "tan", "asin", "acos", "atan",
      "sinh", "cosh", "tanh", "sqrt", "abs", "ln", "log",
      "exp", "floor", "ceil", "round"
    ]);
    for (let i = 0; i < tokens.length; i++) {
      const tok = tokens[i];
      if (i > 0) {
        const prev = tokens[i - 1];
        const prevIsVal =
          prev.t === "num" ||
          (prev.t === "id" && !funcs.has(prev.v)) ||
          (prev.t === "op" && prev.v === ")");
        const currStartsVal =
          tok.t === "num" ||
          tok.t === "id" ||
          (tok.t === "op" && tok.v === "(");
        if (prevIsVal && currStartsVal) {
          expanded.push({ t: "op", v: "*" });
        }
      }
      expanded.push(tok);
    }

    const fnMap = {
      sin: Math.sin, cos: Math.cos, tan: Math.tan,
      asin: Math.asin, acos: Math.acos, atan: Math.atan,
      sinh: Math.sinh, cosh: Math.cosh, tanh: Math.tanh,
      sqrt: Math.sqrt, abs: Math.abs, ln: Math.log,
      log: Math.log10, exp: Math.exp, floor: Math.floor,
      ceil: Math.ceil, round: Math.round
    };
    const constMap = { pi: Math.PI, e: Math.E };

    function parseWithX(xVal) {
      let pos = 0;
      const peek = () => expanded[pos];
      const eat = () => expanded[pos++];

      function parseExpr() {
        let left = parseTerm();
        while (peek() && peek().t === "op" && (peek().v === "+" || peek().v === "-")) {
          const op = eat().v;
          const right = parseTerm();
          left = op === "+" ? left + right : left - right;
        }
        return left;
      }

      function parseTerm() {
        let left = parseUnary();
        while (peek() && peek().t === "op" && (peek().v === "*" || peek().v === "/")) {
          const op = eat().v;
          const right = parseUnary();
          left = op === "*" ? left * right : left / right;
        }
        return left;
      }

      function parseUnary() {
        if (peek() && peek().t === "op" && (peek().v === "+" || peek().v === "-")) {
          const op = eat().v;
          const val = parseUnary();
          return op === "-" ? -val : val;
        }
        return parsePow();
      }

      function parsePow() {
        let base = parsePrimary();
        if (peek() && peek().t === "op" && peek().v === "^") {
          eat();
          const exp = parseUnary();
          base = Math.pow(base, exp);
        }
        return base;
      }

      function parsePrimary() {
        const tok = peek();
        if (!tok) throw new Error("Unexpected end of expression");
        if (tok.t === "num") { eat(); return tok.v; }
        if (tok.t === "op" && tok.v === "(") {
          eat();
          const val = parseExpr();
          if (!peek() || peek().v !== ")") throw new Error("Missing closing ')'");
          eat();
          return val;
        }
        if (tok.t === "id") {
          eat();
          if (tok.v === "x") return xVal;
          if (tok.v in constMap) return constMap[tok.v];
          if (tok.v in fnMap) {
            if (!peek() || peek().v !== "(") throw new Error(`Expected '(' after ${tok.v}`);
            eat();
            const arg = parseExpr();
            if (!peek() || peek().v !== ")") throw new Error(`Missing ')' after ${tok.v}(...)`);
            eat();
            return fnMap[tok.v](arg);
          }
          throw new Error(`Unknown identifier "${tok.v}"`);
        }
        throw new Error(`Unexpected token "${tok.v}"`);
      }

      const result = parseExpr();
      if (pos !== expanded.length) throw new Error(`Unexpected token "${expanded[pos].v}"`);
      return result;
    }

    // Validate syntax once
    parseWithX(0.5);
    return parseWithX;
  }

  // ── 1. 3D SHAPE ROTATOR ─────────────────────────────────────────────────────
  (function init3D() {
    const canvas = document.getElementById("canvas-3d");
    const shapeSel = document.getElementById("s3d-shape");
    const modeSel = document.getElementById("s3d-mode");
    const palSel = document.getElementById("s3d-palette");
    const speedIn = document.getElementById("s3d-speed");
    const speedVal = document.getElementById("s3d-speed-val");
    const fovIn = document.getElementById("s3d-fov");
    const fovVal = document.getElementById("s3d-fov-val");
    const axesChk = document.getElementById("s3d-axes");
    const playBtn = document.getElementById("s3d-play");
    const resetBtn = document.getElementById("s3d-reset");
    const formulaBox = document.getElementById("s3d-formula");

    const palettes = {
      aurora: ["#38bdf8", "#a78bfa"],
      sunset: ["#fb7185", "#fbbf24"],
      matrix: ["#34d399", "#22d3ee"]
    };

    const formulas = {
      cube: "Vertices: (±1, ±1, ±1)\n12 edges · Platonic solid",
      sphere: "x = R·sin φ·cos θ\ny = R·sin φ·sin θ\nz = R·cos φ",
      torus: "x = (R + r·cos v)·cos u\ny = (R + r·cos v)·sin u\nz = r·sin v",
      helix: "x = cos t, y = sin t, z = t / 4",
      klein: "Figure-8 immersion of the non-orientable Klein bottle",
      mobius: "x = (1 + (v/2)cos(u/2))cos u\ny = (1 + (v/2)cos(u/2))sin u\nz = (v/2)sin(u/2)",
      trefoil: "x = sin t + 2sin(2t)\ny = cos t − 2cos(2t)\nz = −sin(3t)"
    };

    function buildShape(name) {
      const verts = [];
      const edges = [];
      const addGrid = (uSteps, vSteps, fn, wrapU = true, wrapV = false) => {
        for (let i = 0; i <= uSteps; i++) {
          const u = i / uSteps;
          for (let j = 0; j <= vSteps; j++) {
            const v = j / vSteps;
            verts.push(fn(u, v));
          }
        }
        const stride = vSteps + 1;
        for (let i = 0; i < uSteps; i++) {
          for (let j = 0; j < vSteps; j++) {
            const a = i * stride + j;
            edges.push([a, a + 1]);
            edges.push([a, a + stride]);
          }
        }
        if (wrapU) {
          for (let j = 0; j < vSteps; j++) {
            edges.push([uSteps * stride + j, j]);
          }
        }
        if (wrapV) {
          for (let i = 0; i < uSteps; i++) {
            edges.push([i * stride + vSteps, i * stride]);
          }
        }
      };

      if (name === "cube") {
        const s = 1.1;
        for (const x of [-s, s]) for (const y of [-s, s]) for (const z of [-s, s]) verts.push([x, y, z]);
        const e = [[0,1],[0,2],[0,4],[1,3],[1,5],[2,3],[2,6],[3,7],[4,5],[4,6],[5,7],[6,7]];
        return { verts, edges: e };
      }
      if (name === "sphere") {
        addGrid(22, 14, (u, v) => {
          const th = u * Math.PI * 2;
          const ph = v * Math.PI;
          return [1.45 * Math.sin(ph) * Math.cos(th), 1.45 * Math.cos(ph), 1.45 * Math.sin(ph) * Math.sin(th)];
        }, true, false);
        return { verts, edges };
      }
      if (name === "torus") {
        addGrid(30, 16, (u, v) => {
          const a = u * Math.PI * 2;
          const b = v * Math.PI * 2;
          const R = 1.25, r = 0.52;
          return [(R + r * Math.cos(b)) * Math.cos(a), r * Math.sin(b), (R + r * Math.cos(b)) * Math.sin(a)];
        }, true, true);
        return { verts, edges };
      }
      if (name === "helix") {
        const n = 220;
        for (let i = 0; i < n; i++) {
          const t = (i / (n - 1)) * Math.PI * 8 - Math.PI * 4;
          verts.push([Math.cos(t), t / 7.5, Math.sin(t)]);
          if (i > 0) edges.push([i - 1, i]);
        }
        // Double helix rungs
        for (let i = 0; i < n; i++) {
          const t = (i / (n - 1)) * Math.PI * 8 - Math.PI * 4;
          verts.push([Math.cos(t + Math.PI), t / 7.5, Math.sin(t + Math.PI)]);
          if (i > 0) edges.push([n + i - 1, n + i]);
          if (i % 8 === 0) edges.push([i, n + i]);
        }
        return { verts, edges };
      }
      if (name === "klein") {
        addGrid(32, 18, (uNorm, vNorm) => {
          const u = uNorm * Math.PI * 2;
          const v = vNorm * Math.PI * 2;
          const r = 1.5;
          const x = (r + Math.cos(u / 2) * Math.sin(v) - Math.sin(u / 2) * Math.sin(2 * v)) * Math.cos(u);
          const z = (r + Math.cos(u / 2) * Math.sin(v) - Math.sin(u / 2) * Math.sin(2 * v)) * Math.sin(u);
          const y = Math.sin(u / 2) * Math.sin(v) + Math.cos(u / 2) * Math.sin(2 * v);
          return [x * 0.65, y * 0.85, z * 0.65];
        }, true, true);
        return { verts, edges };
      }
      if (name === "mobius") {
        addGrid(36, 8, (uNorm, vNorm) => {
          const u = uNorm * Math.PI * 2;
          const v = (vNorm - 0.5) * 1.1;
          const x = (1.25 + v * Math.cos(u / 2)) * Math.cos(u);
          const z = (1.25 + v * Math.cos(u / 2)) * Math.sin(u);
          const y = v * Math.sin(u / 2);
          return [x, y, z];
        }, false, false);
        return { verts, edges };
      }
      // trefoil knot
      const n = 220;
      for (let i = 0; i < n; i++) {
        const t = (i / n) * Math.PI * 2;
        const x = Math.sin(t) + 2 * Math.sin(2 * t);
        const y = Math.cos(t) - 2 * Math.cos(2 * t);
        const z = -Math.sin(3 * t);
        verts.push([x * 0.55, y * 0.55, z * 0.65]);
        edges.push([i, (i + 1) % n]);
      }
      return { verts, edges };
    }

    let geom = buildShape(shapeSel.value);
    formulaBox.textContent = formulas[shapeSel.value];
    let rotX = 0.45, rotY = 0.6, zoom = 4.6, playing = true;
    let dragging = false, lastX = 0, lastY = 0;

    function project(p, w, h, fov) {
      const cy = Math.cos(rotY), sy = Math.sin(rotY);
      const cx = Math.cos(rotX), sx = Math.sin(rotX);
      const x1 = p[0] * cy - p[2] * sy;
      const z1 = p[0] * sy + p[2] * cy;
      const y2 = p[1] * cx - z1 * sx;
      const z2 = p[1] * sx + z1 * cx;
      const d = zoom + z2;
      const s = fov / Math.max(0.4, d);
      return [w / 2 + x1 * s, h / 2 - y2 * s, z2];
    }

    function draw() {
      const { ctx, w, h } = fitCanvas(canvas);
      ctx.clearRect(0, 0, w, h);
      const fov = Number(fovIn.value);
      const mode = modeSel.value;
      const [c1, c2] = palettes[palSel.value];

      if (axesChk.checked) {
        const o = project([0, 0, 0], w, h, fov);
        const axes = [
          { p: [1.8, 0, 0], color: "#fb7185", label: "x" },
          { p: [0, 1.8, 0], color: "#34d399", label: "y" },
          { p: [0, 0, 1.8], color: "#38bdf8", label: "z" }
        ];
        ctx.font = "12px monospace";
        axes.forEach((ax) => {
          const e = project(ax.p, w, h, fov);
          ctx.strokeStyle = ax.color;
          ctx.globalAlpha = 0.55;
          ctx.lineWidth = 1.4;
          ctx.beginPath();
          ctx.moveTo(o[0], o[1]);
          ctx.lineTo(e[0], e[1]);
          ctx.stroke();
          ctx.fillStyle = ax.color;
          ctx.fillText(ax.label, e[0] + 4, e[1] - 4);
        });
        ctx.globalAlpha = 1;
      }

      const proj = geom.verts.map((v) => project(v, w, h, fov));
      const grad = ctx.createLinearGradient(0, 0, w, h);
      grad.addColorStop(0, c1);
      grad.addColorStop(1, c2);

      if (mode === "wire" || mode === "both") {
        ctx.strokeStyle = grad;
        ctx.lineWidth = shapeSel.value === "cube" || shapeSel.value === "trefoil" || shapeSel.value === "helix" ? 2.4 : 1.05;
        for (const [a, b] of geom.edges) {
          const pa = proj[a], pb = proj[b];
          const depth = (pa[2] + pb[2]) * 0.5;
          ctx.globalAlpha = Math.max(0.18, Math.min(0.95, 0.72 - depth * 0.25));
          ctx.beginPath();
          ctx.moveTo(pa[0], pa[1]);
          ctx.lineTo(pb[0], pb[1]);
          ctx.stroke();
        }
        ctx.globalAlpha = 1;
      }

      if (mode === "points" || mode === "both") {
        for (const p of proj) {
          const alpha = Math.max(0.2, Math.min(1, 0.75 - p[2] * 0.28));
          const rad = mode === "points" ? Math.max(1.5, 3.3 - p[2] * 0.8) : 2;
          ctx.fillStyle = p[2] < 0 ? c1 : c2;
          ctx.globalAlpha = alpha;
          ctx.beginPath();
          ctx.arc(p[0], p[1], rad, 0, Math.PI * 2);
          ctx.fill();
        }
        ctx.globalAlpha = 1;
      }
    }

    function loop() {
      if (activeTab === "shape3d") {
        if (playing && !dragging) {
          const sp = Number(speedIn.value);
          rotY += 0.011 * sp;
          rotX += 0.004 * sp;
        }
        draw();
      }
      requestAnimationFrame(loop);
    }

    canvas.addEventListener("pointerdown", (e) => {
      dragging = true; lastX = e.clientX; lastY = e.clientY;
      canvas.setPointerCapture(e.pointerId);
    });
    canvas.addEventListener("pointermove", (e) => {
      if (!dragging) return;
      rotY += (e.clientX - lastX) * 0.008;
      rotX += (e.clientY - lastY) * 0.008;
      lastX = e.clientX; lastY = e.clientY;
    });
    canvas.addEventListener("pointerup", () => { dragging = false; });
    canvas.addEventListener("wheel", (e) => {
      e.preventDefault();
      zoom = Math.max(2.2, Math.min(10, zoom + e.deltaY * 0.003));
    }, { passive: false });

    shapeSel.addEventListener("change", () => {
      geom = buildShape(shapeSel.value);
      formulaBox.textContent = formulas[shapeSel.value];
    });
    speedIn.addEventListener("input", () => { speedVal.textContent = `${Number(speedIn.value).toFixed(1)}×`; });
    fovIn.addEventListener("input", () => { fovVal.textContent = fovIn.value; });
    playBtn.addEventListener("click", () => {
      playing = !playing;
      playBtn.textContent = playing ? "Pause" : "Play";
    });
    resetBtn.addEventListener("click", () => { rotX = 0.45; rotY = 0.6; zoom = 4.6; });

    tabHooks.shape3d = draw;
    loop();
  })();

  // ── 2. HEART CURVE STUDIO ───────────────────────────────────────────────────
  (function initHeart() {
    const canvas = document.getElementById("canvas-heart");
    const modeSel = document.getElementById("heart-mode");
    const scaleIn = document.getElementById("heart-scale");
    const scaleVal = document.getElementById("heart-scale-val");
    const ampIn = document.getElementById("heart-amp");
    const ampVal = document.getElementById("heart-amp-val");
    const speedIn = document.getElementById("heart-speed");
    const speedVal = document.getElementById("heart-speed-val");
    const glowChk = document.getElementById("heart-glow");
    const playBtn = document.getElementById("heart-play");
    const resetBtn = document.getElementById("heart-reset");
    const hud = document.getElementById("heart-hud");

    let playing = true, t = 0;

    function draw() {
      const { ctx, w, h } = fitCanvas(canvas);
      ctx.clearRect(0, 0, w, h);

      const baseS = Number(scaleIn.value);
      const amp = Number(ampIn.value);
      const s = baseS + amp * Math.sin(t);
      const mode = modeSel.value;
      const cx = w / 2, cy = h / 2;
      const span = Math.min(w, h) * 0.24;

      // Subtle grid
      ctx.strokeStyle = "rgba(139,155,184,0.12)";
      ctx.lineWidth = 1;
      for (let gx = -2; gx <= 2; gx += 0.5) {
        ctx.beginPath(); ctx.moveTo(cx + gx * span, 0); ctx.lineTo(cx + gx * span, h); ctx.stroke();
      }
      for (let gy = -2; gy <= 2; gy += 0.5) {
        ctx.beginPath(); ctx.moveTo(0, cy - gy * span); ctx.lineTo(w, cy - gy * span); ctx.stroke();
      }
      ctx.strokeStyle = "rgba(139,155,184,0.32)";
      ctx.beginPath(); ctx.moveTo(0, cy); ctx.lineTo(w, cy); ctx.moveTo(cx, 0); ctx.lineTo(cx, h); ctx.stroke();

      if (mode === "implicit" || mode === "both") {
        // Offscreen pixel contour for exact (s*(x^2+y^2-1))^3 - x^2*y^3 = 0
        const step = 4;
        const glow = glowChk.checked;
        for (let py = 0; py < h; py += step) {
          const y = (cy - py) / span;
          const y2 = y * y;
          const y3 = y2 * y;
          for (let px = 0; px < w; px += step) {
            const x = (px - cx) / span;
            const x2 = x * x;
            const a = s * (x2 + y2 - 1);
            const F = a * a * a - x2 * y3;
            if (Math.abs(F) < 0.095) {
              ctx.fillStyle = "#fb7185";
              ctx.fillRect(px, py, step, step);
            } else if (glow && F < 0) {
              const intensity = Math.min(0.45, Math.abs(F) * 0.25);
              ctx.fillStyle = `rgba(244,63,94,${intensity.toFixed(3)})`;
              ctx.fillRect(px, py, step, step);
            }
          }
        }
      }

      if (mode === "parametric" || mode === "both") {
        const pScale = (span / 14) / Math.sqrt(Math.max(0.4, s));
        ctx.strokeStyle = mode === "both" ? "#38bdf8" : "#fb7185";
        ctx.lineWidth = 2.8;
        ctx.beginPath();
        for (let i = 0; i <= 360; i++) {
          const a = (i / 360) * Math.PI * 2;
          const px = 16 * Math.pow(Math.sin(a), 3);
          const py = 13 * Math.cos(a) - 5 * Math.cos(2 * a) - 2 * Math.cos(3 * a) - Math.cos(4 * a);
          const sx = cx + px * pScale;
          const sy = cy - (py + 2) * pScale;
          if (i === 0) ctx.moveTo(sx, sy); else ctx.lineTo(sx, sy);
        }
        ctx.closePath();
        ctx.stroke();
      }

      hud.textContent = `s = ${s.toFixed(3)} · (s(x² + y² − 1))³ = x²y³`;
    }

    function loop() {
      if (activeTab === "heart") {
        if (playing) t += 0.05 * Number(speedIn.value);
        draw();
      }
      requestAnimationFrame(loop);
    }

    scaleIn.addEventListener("input", () => { scaleVal.textContent = Number(scaleIn.value).toFixed(2); });
    ampIn.addEventListener("input", () => { ampVal.textContent = Number(ampIn.value).toFixed(2); });
    speedIn.addEventListener("input", () => { speedVal.textContent = `${Number(speedIn.value).toFixed(1)}×`; });
    playBtn.addEventListener("click", () => {
      playing = !playing;
      playBtn.textContent = playing ? "Pause Pulse" : "Play Pulse";
    });
    resetBtn.addEventListener("click", () => {
      scaleIn.value = 1; ampIn.value = 0.10; speedIn.value = 1.2; t = 0;
      scaleVal.textContent = "1.00"; ampVal.textContent = "0.10"; speedVal.textContent = "1.2×";
    });
    tabHooks.heart = draw;
    loop();
  })();

  // ── 3. POLAR CARDIOID TRACER ────────────────────────────────────────────────
  (function initPolar() {
    const canvas = document.getElementById("canvas-polar");
    const aIn = document.getElementById("polar-a");
    const bIn = document.getElementById("polar-b");
    const kIn = document.getElementById("polar-k");
    const pIn = document.getElementById("polar-p");
    const thIn = document.getElementById("polar-theta");
    const playBtn = document.getElementById("polar-play");
    const restartBtn = document.getElementById("polar-restart");
    const hud = document.getElementById("polar-hud");
    const readout = document.getElementById("polar-readout");

    const vals = {
      a: document.getElementById("polar-a-val"),
      b: document.getElementById("polar-b-val"),
      k: document.getElementById("polar-k-val"),
      p: document.getElementById("polar-p-val"),
      th: document.getElementById("polar-theta-val")
    };

    let playing = true, theta = 0;

    function syncLabels() {
      vals.a.textContent = Number(aIn.value).toFixed(2);
      vals.b.textContent = Number(bIn.value).toFixed(2);
      vals.k.textContent = kIn.value;
      vals.p.textContent = Number(pIn.value).toFixed(2);
      vals.th.textContent = `${theta.toFixed(2)} rad`;
    }

    function draw() {
      const { ctx, w, h } = fitCanvas(canvas);
      ctx.clearRect(0, 0, w, h);

      const a = Number(aIn.value);
      const b = Number(bIn.value);
      const k = Number(kIn.value);
      const phi = Number(pIn.value);
      const cx = w / 2, cy = h / 2;
      const maxR = Math.max(2, Math.abs(a) + Math.abs(b) + 0.25);
      const scale = (Math.min(w, h) * 0.41) / maxR;

      // Polar grid
      ctx.strokeStyle = "rgba(139,155,184,0.16)";
      ctx.lineWidth = 1;
      for (let rad = 0.5; rad <= maxR; rad += 0.5) {
        ctx.beginPath(); ctx.arc(cx, cy, rad * scale, 0, Math.PI * 2); ctx.stroke();
      }
      for (let i = 0; i < 12; i++) {
        const ang = (i / 12) * Math.PI * 2;
        ctx.beginPath();
        ctx.moveTo(cx, cy);
        ctx.lineTo(cx + Math.cos(ang) * maxR * scale, cy - Math.sin(ang) * maxR * scale);
        ctx.stroke();
      }

      // Ghost full curve
      ctx.strokeStyle = "rgba(56,189,248,0.22)";
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      for (let i = 0; i <= 500; i++) {
        const t = (i / 500) * Math.PI * 2;
        const r = a + b * Math.sin(k * t + phi);
        const x = cx + r * Math.cos(t) * scale;
        const y = cy - r * Math.sin(t) * scale;
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();

      // Active traced curve
      const steps = Math.max(2, Math.floor((theta / (Math.PI * 2)) * 500));
      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = 3;
      ctx.beginPath();
      for (let i = 0; i <= steps; i++) {
        const t = (i / 500) * Math.PI * 2;
        const r = a + b * Math.sin(k * t + phi);
        const x = cx + r * Math.cos(t) * scale;
        const y = cy - r * Math.sin(t) * scale;
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      }
      ctx.stroke();

      const rNow = a + b * Math.sin(k * theta + phi);
      const px = cx + rNow * Math.cos(theta) * scale;
      const py = cy - rNow * Math.sin(theta) * scale;

      // Radius arm
      ctx.strokeStyle = "rgba(251,113,133,0.7)";
      ctx.lineWidth = 1.8;
      ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(px, py); ctx.stroke();

      ctx.fillStyle = "#fb7185";
      ctx.beginPath(); ctx.arc(px, py, 6, 0, Math.PI * 2); ctx.fill();

      hud.textContent = `θ = ${theta.toFixed(2)} rad (${(theta * 180 / Math.PI).toFixed(0)}°) · r = ${rNow.toFixed(2)}`;
      readout.textContent =
        `r = ${a.toFixed(2)} + (${b.toFixed(2)})·sin(${k}θ + ${phi.toFixed(2)})\n` +
        `x = r·cos θ = ${(rNow * Math.cos(theta)).toFixed(3)}\n` +
        `y = r·sin θ = ${(rNow * Math.sin(theta)).toFixed(3)}`;
    }

    function loop() {
      if (activeTab === "polar") {
        if (playing) {
          theta = (theta + 0.025) % (Math.PI * 2);
          thIn.value = theta.toFixed(3);
          syncLabels();
        }
        draw();
      }
      requestAnimationFrame(loop);
    }

    [aIn, bIn, kIn, pIn].forEach((el) => el.addEventListener("input", syncLabels));
    thIn.addEventListener("input", () => {
      playing = false;
      playBtn.textContent = "Play Trace";
      theta = Number(thIn.value);
      syncLabels();
    });
    document.querySelectorAll("[data-polar]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const [a, b, k, p] = btn.dataset.polar.split(",");
        aIn.value = a; bIn.value = b; kIn.value = k; pIn.value = p;
        theta = 0; syncLabels();
      });
    });
    playBtn.addEventListener("click", () => {
      playing = !playing;
      playBtn.textContent = playing ? "Pause Trace" : "Play Trace";
    });
    restartBtn.addEventListener("click", () => { theta = 0; playing = true; playBtn.textContent = "Pause Trace"; });
    syncLabels();
    tabHooks.polar = draw;
    loop();
  })();

  // ── 4. GRAPHING CALCULATOR ──────────────────────────────────────────────────
  (function initGraph() {
    const canvas = document.getElementById("canvas-graph");
    const input = document.getElementById("graph-input");
    const addBtn = document.getElementById("graph-add");
    const errBox = document.getElementById("graph-error");
    const listEl = document.getElementById("graph-list");
    const tangentChk = document.getElementById("graph-tangent");
    const hud = document.getElementById("graph-hud");
    const sciIn = document.getElementById("sci-input");
    const sciOut = document.getElementById("sci-result");

    const colors = ["#38bdf8", "#fb7185", "#34d399", "#fbbf24", "#a78bfa", "#fb923c"];
    const equations = [];
    let viewX = 0, viewY = 0, ppu = 52; // pixels per unit
    let dragging = false, lx = 0, ly = 0, hoverX = null;

    function addEquation(expr) {
      errBox.textContent = "";
      try {
        const fn = compileMath(expr);
        equations.push({ expr, fn, color: colors[equations.length % colors.length] });
        renderList();
        draw();
      } catch (e) {
        errBox.textContent = e.message;
      }
    }

    function renderList() {
      listEl.innerHTML = "";
      equations.forEach((eq, idx) => {
        const li = document.createElement("li");
        li.className = "eq-item";
        li.innerHTML =
          `<span class="eq-swatch" style="background:${eq.color}"></span>` +
          `<span class="eq-expr">y = ${eq.expr}</span>` +
          `<button class="eq-remove" aria-label="Remove equation">×</button>`;
        li.querySelector(".eq-remove").addEventListener("click", () => {
          equations.splice(idx, 1);
          renderList();
          draw();
        });
        listEl.appendChild(li);
      });
    }

    function draw() {
      const { ctx, w, h } = fitCanvas(canvas);
      ctx.clearRect(0, 0, w, h);

      const toSX = (x) => w / 2 + (x - viewX) * ppu;
      const toSY = (y) => h / 2 - (y - viewY) * ppu;
      const toWX = (sx) => viewX + (sx - w / 2) / ppu;

      // Grid step
      const rawStep = 65 / ppu;
      const mag = Math.pow(10, Math.floor(Math.log10(rawStep)));
      const step = [1, 2, 5, 10].map((m) => m * mag).find((s) => s >= rawStep) || 1;

      const xMin = toWX(0), xMax = toWX(w);
      const yMin = viewY - h / (2 * ppu), yMax = viewY + h / (2 * ppu);

      ctx.strokeStyle = "rgba(139,155,184,0.12)";
      ctx.lineWidth = 1;
      ctx.fillStyle = "#64748b";
      ctx.font = "11px monospace";

      for (let gx = Math.floor(xMin / step) * step; gx <= xMax; gx += step) {
        const sx = toSX(gx);
        ctx.beginPath(); ctx.moveTo(sx, 0); ctx.lineTo(sx, h); ctx.stroke();
        if (Math.abs(gx) > 1e-9) ctx.fillText(Number(gx.toFixed(2)), sx + 3, Math.min(h - 6, Math.max(12, toSY(0) + 13)));
      }
      for (let gy = Math.floor(yMin / step) * step; gy <= yMax; gy += step) {
        const sy = toSY(gy);
        ctx.beginPath(); ctx.moveTo(0, sy); ctx.lineTo(w, sy); ctx.stroke();
        if (Math.abs(gy) > 1e-9) ctx.fillText(Number(gy.toFixed(2)), Math.min(w - 38, Math.max(4, toSX(0) + 5)), sy - 3);
      }

      // Main axes
      ctx.strokeStyle = "rgba(230,236,248,0.45)";
      ctx.lineWidth = 1.4;
      ctx.beginPath();
      ctx.moveTo(0, toSY(0)); ctx.lineTo(w, toSY(0));
      ctx.moveTo(toSX(0), 0); ctx.lineTo(toSX(0), h);
      ctx.stroke();

      // Curves
      equations.forEach((eq) => {
        ctx.strokeStyle = eq.color;
        ctx.lineWidth = 2.4;
        ctx.beginPath();
        let penDown = false;
        let prevY = 0;
        for (let sx = 0; sx <= w; sx += 1.5) {
          const x = toWX(sx);
          let y;
          try { y = eq.fn(x); } catch { y = NaN; }
          if (!Number.isFinite(y) || Math.abs(y - viewY) > h / ppu * 4) {
            penDown = false;
            continue;
          }
          const sy = toSY(y);
          if (!penDown || Math.abs(sy - prevY) > h * 0.8) ctx.moveTo(sx, sy);
          else ctx.lineTo(sx, sy);
          prevY = sy;
          penDown = true;
        }
        ctx.stroke();
      });

      // Hover crosshair + tangent
      if (hoverX !== null && equations.length > 0) {
        const hx = toSX(hoverX);
        ctx.strokeStyle = "rgba(139,155,184,0.3)";
        ctx.setLineDash([4, 4]);
        ctx.beginPath(); ctx.moveTo(hx, 0); ctx.lineTo(hx, h); ctx.stroke();
        ctx.setLineDash([]);

        const parts = [`x = ${hoverX.toFixed(3)}`];
        equations.forEach((eq, i) => {
          const y = eq.fn(hoverX);
          if (!Number.isFinite(y)) return;
          const sy = toSY(y);
          ctx.fillStyle = eq.color;
          ctx.beginPath(); ctx.arc(hx, sy, 4.5, 0, Math.PI * 2); ctx.fill();
          if (i === 0) {
            const dx = 1e-4;
            const slope = (eq.fn(hoverX + dx) - eq.fn(hoverX - dx)) / (2 * dx);
            parts.push(`f(x) = ${y.toFixed(3)}`);
            if (Number.isFinite(slope)) {
              parts.push(`f'(x) = ${slope.toFixed(3)}`);
              if (tangentChk.checked) {
                const spanX = 1.6 * (60 / ppu);
                ctx.strokeStyle = "rgba(251,191,36,0.75)";
                ctx.lineWidth = 1.6;
                ctx.beginPath();
                ctx.moveTo(toSX(hoverX - spanX), toSY(y - slope * spanX));
                ctx.lineTo(toSX(hoverX + spanX), toSY(y + slope * spanX));
                ctx.stroke();
              }
            }
          }
        });
        hud.textContent = parts.join(" · ");
      }
    }

    function evalSci() {
      try {
        const val = compileMath(sciIn.value)(0);
        sciOut.style.color = "#34d399";
        sciOut.textContent = Number.isFinite(val) ? `= ${Number(val.toPrecision(8))}` : "= undefined";
      } catch (e) {
        sciOut.style.color = "#fb7185";
        sciOut.textContent = e.message;
      }
    }

    addBtn.addEventListener("click", () => addEquation(input.value));
    input.addEventListener("keydown", (e) => { if (e.key === "Enter") addEquation(input.value); });
    document.querySelectorAll("[data-eq]").forEach((btn) => {
      btn.addEventListener("click", () => {
        input.value = btn.dataset.eq;
        addEquation(btn.dataset.eq);
      });
    });
    tangentChk.addEventListener("change", draw);
    sciIn.addEventListener("input", evalSci);

    document.getElementById("graph-zoom-in").addEventListener("click", () => { ppu *= 1.3; draw(); });
    document.getElementById("graph-zoom-out").addEventListener("click", () => { ppu = Math.max(8, ppu / 1.3); draw(); });
    document.getElementById("graph-reset").addEventListener("click", () => { viewX = 0; viewY = 0; ppu = 52; draw(); });

    canvas.addEventListener("pointerdown", (e) => { dragging = true; lx = e.clientX; ly = e.clientY; canvas.setPointerCapture(e.pointerId); });
    canvas.addEventListener("pointermove", (e) => {
      const rect = canvas.getBoundingClientRect();
      if (dragging) {
        viewX -= (e.clientX - lx) / ppu;
        viewY += (e.clientY - ly) / ppu;
        lx = e.clientX; ly = e.clientY;
      }
      hoverX = viewX + ((e.clientX - rect.left) - rect.width / 2) / ppu;
      draw();
    });
    canvas.addEventListener("pointerup", () => { dragging = false; });
    canvas.addEventListener("pointerleave", () => { hoverX = null; draw(); });
    canvas.addEventListener("wheel", (e) => {
      e.preventDefault();
      ppu = Math.max(8, Math.min(400, ppu * (e.deltaY < 0 ? 1.14 : 0.88)));
      draw();
    }, { passive: false });

    addEquation("sin(x) * x");
    evalSci();
    tabHooks.graph = draw;
  })();

  // ── 5. Z-TRANSFORM & POLE-ZERO LAB ──────────────────────────────────────────
  (function initZ() {
    const zCanvas = document.getElementById("canvas-zplane");
    const iCanvas = document.getElementById("canvas-impulse");
    const fCanvas = document.getElementById("canvas-freq");
    const rIn = document.getElementById("z-r");
    const wIn = document.getElementById("z-w");
    const conjChk = document.getElementById("z-conj");
    const zeroIn = document.getElementById("z-zero");
    const rVal = document.getElementById("z-r-val");
    const wVal = document.getElementById("z-w-val");
    const zVal = document.getElementById("z-zero-val");
    const statusEl = document.getElementById("z-status");
    const formulaEl = document.getElementById("z-formula");

    let draggingPole = false;

    function getParams() {
      const r = Number(rIn.value);
      const w0 = Number(wIn.value);
      const conj = conjChk.checked;
      const z0 = Number(zeroIn.value);
      // Denominator A(z^-1) = 1 + a1 z^-1 + a2 z^-2
      const a1 = conj ? -2 * r * Math.cos(w0) : -r;
      const a2 = conj ? r * r : 0;
      // Numerator B(z^-1) = 1 - z0 z^-1
      const b0 = 1, b1 = -z0;
      return { r, w0, conj, z0, a1, a2, b0, b1 };
    }

    function computeImpulse(p, N = 36) {
      const h = new Array(N).fill(0);
      for (let n = 0; n < N; n++) {
        const x = n === 0 ? 1 : 0;
        const x1 = n === 1 ? 1 : 0;
        const y1 = n >= 1 ? h[n - 1] : 0;
        const y2 = n >= 2 ? h[n - 2] : 0;
        h[n] = p.b0 * x + p.b1 * x1 - p.a1 * y1 - p.a2 * y2;
      }
      return h;
    }

    function drawAll() {
      const p = getParams();
      rVal.textContent = p.r.toFixed(2);
      wVal.textContent = `${p.w0.toFixed(2)} rad`;
      zVal.textContent = p.z0.toFixed(2);

      if (p.r < 0.995) {
        statusEl.className = "status-badge stable";
        statusEl.textContent = "STABLE (|p| < 1)";
      } else if (p.r <= 1.005) {
        statusEl.className = "status-badge marginal";
        statusEl.textContent = "MARGINALLY STABLE (|p| = 1)";
      } else {
        statusEl.className = "status-badge unstable";
        statusEl.textContent = "UNSTABLE (|p| > 1)";
      }

      const numStr = Math.abs(p.z0) < 0.005 ? "1" : `1 ${p.z0 > 0 ? "−" : "+"} ${Math.abs(p.z0).toFixed(2)}z⁻¹`;
      const denStr = p.conj
        ? `1 ${p.a1 >= 0 ? "+" : "−"} ${Math.abs(p.a1).toFixed(2)}z⁻¹ + ${p.a2.toFixed(2)}z⁻²`
        : `1 ${p.a1 >= 0 ? "+" : "−"} ${Math.abs(p.a1).toFixed(2)}z⁻¹`;
      formulaEl.textContent = `H(z) = (${numStr}) / (${denStr})\nPole: ${p.r.toFixed(2)}·e^(±j${p.w0.toFixed(2)})`;

      drawZPlane(p);
      drawImpulse(p);
      drawFreq(p);
    }

    function drawZPlane(p) {
      const { ctx, w, h } = fitCanvas(zCanvas);
      ctx.clearRect(0, 0, w, h);
      const cx = w / 2, cy = h / 2;
      const unit = Math.min(w, h) * 0.34;

      // ROC shading outside |p|
      ctx.fillStyle = p.r < 1 ? "rgba(52,211,153,0.06)" : "rgba(251,113,133,0.06)";
      ctx.beginPath();
      ctx.rect(0, 0, w, h);
      ctx.arc(cx, cy, p.r * unit, 0, Math.PI * 2, true);
      ctx.fill();

      // Unit circle
      ctx.strokeStyle = "rgba(56,189,248,0.65)";
      ctx.lineWidth = 2;
      ctx.setLineDash([6, 4]);
      ctx.beginPath(); ctx.arc(cx, cy, unit, 0, Math.PI * 2); ctx.stroke();
      ctx.setLineDash([]);

      // Axes
      ctx.strokeStyle = "rgba(139,155,184,0.35)";
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(0, cy); ctx.lineTo(w, cy);
      ctx.moveTo(cx, 0); ctx.lineTo(cx, h);
      ctx.stroke();

      ctx.fillStyle = "#8b9bb8";
      ctx.font = "11px monospace";
      ctx.fillText("Re", w - 24, cy - 6);
      ctx.fillText("Im", cx + 6, 16);
      ctx.fillText("|z|=1", cx + unit + 6, cy - 6);

      // Zero (O)
      const zx = cx + p.z0 * unit;
      ctx.strokeStyle = "#34d399";
      ctx.lineWidth = 2.6;
      ctx.beginPath(); ctx.arc(zx, cy, 8, 0, Math.PI * 2); ctx.stroke();

      // Poles (X)
      const drawX = (x, y) => {
        const px = cx + x * unit, py = cy - y * unit;
        ctx.strokeStyle = p.r > 1.005 ? "#fb7185" : "#fbbf24";
        ctx.lineWidth = 3;
        ctx.beginPath();
        ctx.moveTo(px - 8, py - 8); ctx.lineTo(px + 8, py + 8);
        ctx.moveTo(px + 8, py - 8); ctx.lineTo(px - 8, py + 8);
        ctx.stroke();
      };
      const pr = p.r * Math.cos(p.w0);
      const pi = p.conj ? p.r * Math.sin(p.w0) : 0;
      drawX(pr, pi);
      if (p.conj && Math.abs(pi) > 1e-4) drawX(pr, -pi);
    }

    function drawImpulse(p) {
      const { ctx, w, h } = fitCanvas(iCanvas);
      ctx.clearRect(0, 0, w, h);
      const data = computeImpulse(p, 36);
      const maxAbs = Math.max(1, ...data.map((v) => Math.abs(v)));
      const padL = 28, padR = 16, padT = 18, padB = 34;
      const plotW = w - padL - padR, plotH = h - padT - padB;
      const zeroY = padT + plotH / 2;

      ctx.strokeStyle = "rgba(139,155,184,0.35)";
      ctx.beginPath(); ctx.moveTo(padL, zeroY); ctx.lineTo(w - padR, zeroY); ctx.stroke();

      data.forEach((v, n) => {
        const x = padL + (n / (data.length - 1)) * plotW;
        const y = zeroY - (v / maxAbs) * (plotH * 0.44);
        ctx.strokeStyle = "#38bdf8";
        ctx.lineWidth = 2;
        ctx.beginPath(); ctx.moveTo(x, zeroY); ctx.lineTo(x, y); ctx.stroke();
        ctx.fillStyle = "#a78bfa";
        ctx.beginPath(); ctx.arc(x, y, 3.2, 0, Math.PI * 2); ctx.fill();
      });
    }

    function drawFreq(p) {
      const { ctx, w, h } = fitCanvas(fCanvas);
      ctx.clearRect(0, 0, w, h);
      const padL = 28, padR = 16, padT = 18, padB = 34;
      const plotW = w - padL - padR, plotH = h - padT - padB;

      const N = 160;
      const mags = [];
      for (let i = 0; i <= N; i++) {
        const om = (i / N) * Math.PI;
        const nr = p.b0 + p.b1 * Math.cos(om);
        const ni = -p.b1 * Math.sin(om);
        const dr = 1 + p.a1 * Math.cos(om) + p.a2 * Math.cos(2 * om);
        const di = -p.a1 * Math.sin(om) - p.a2 * Math.sin(2 * om);
        const mag = Math.hypot(nr, ni) / Math.max(0.02, Math.hypot(dr, di));
        mags.push(Math.min(20, mag));
      }
      const maxM = Math.max(1.5, ...mags);

      ctx.strokeStyle = "rgba(139,155,184,0.2)";
      ctx.beginPath(); ctx.moveTo(padL, padT + plotH); ctx.lineTo(w - padR, padT + plotH); ctx.stroke();

      ctx.strokeStyle = "#34d399";
      ctx.lineWidth = 2.4;
      ctx.beginPath();
      mags.forEach((m, i) => {
        const x = padL + (i / N) * plotW;
        const y = padT + plotH - (m / maxM) * plotH * 0.92;
        if (i === 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
      });
      ctx.stroke();

      ctx.fillStyle = "#8b9bb8";
      ctx.font = "11px monospace";
      ctx.fillText("0", padL, h - 14);
      ctx.fillText("π/2", padL + plotW / 2 - 10, h - 14);
      ctx.fillText("π", w - padR - 8, h - 14);
    }

    function updatePoleFromPointer(e) {
      const rect = zCanvas.getBoundingClientRect();
      const cx = rect.width / 2, cy = rect.height / 2;
      const unit = Math.min(rect.width, rect.height) * 0.34;
      const re = (e.clientX - rect.left - cx) / unit;
      const im = (cy - (e.clientY - rect.top)) / unit;
      const r = Math.min(1.25, Math.hypot(re, im));
      const ang = Math.abs(Math.atan2(im, re));
      rIn.value = r.toFixed(2);
      wIn.value = ang.toFixed(2);
      drawAll();
    }

    zCanvas.addEventListener("pointerdown", (e) => {
      draggingPole = true;
      zCanvas.setPointerCapture(e.pointerId);
      updatePoleFromPointer(e);
    });
    zCanvas.addEventListener("pointermove", (e) => { if (draggingPole) updatePoleFromPointer(e); });
    zCanvas.addEventListener("pointerup", () => { draggingPole = false; });

    [rIn, wIn, conjChk, zeroIn].forEach((el) => el.addEventListener("input", drawAll));
    document.querySelectorAll("[data-z]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const [r, w0, c, z0] = btn.dataset.z.split(",");
        rIn.value = r; wIn.value = w0; conjChk.checked = c === "1"; zeroIn.value = z0;
        drawAll();
      });
    });

    tabHooks.ztransform = drawAll;
  })();

  // ── 6. MAZE RACE ────────────────────────────────────────────────────────────
  (function initMaze() {
    const canvas = document.getElementById("canvas-maze");
    const densityIn = document.getElementById("maze-density");
    const densityVal = document.getElementById("maze-density-val");
    const statusEl = document.getElementById("maze-status");
    const stepsEl = document.getElementById("maze-steps");

    const ROWS = 17, COLS = 27;
    let baseMaze = [], p1 = [1, 1], p2 = [ROWS - 2, COLS - 2];
    const target = [Math.floor(ROWS / 2), Math.floor(COLS / 2)];
    let over = false, steps = 0;

    function generateMaze() {
      const dens = Number(densityIn.value) / 100;
      baseMaze = Array.from({ length: ROWS }, (_, r) =>
        Array.from({ length: COLS }, (_, c) =>
          r === 0 || c === 0 || r === ROWS - 1 || c === COLS - 1 ? 1 : (Math.random() < dens ? 1 : 0)
        )
      );
      baseMaze[1][1] = 0;
      baseMaze[ROWS - 2][COLS - 2] = 0;
      baseMaze[target[0]][target[1]] = 0;
      // Clear neighbors around starts & target so race stays playable
      [[1,2],[2,1],[ROWS-2,COLS-3],[ROWS-3,COLS-2],[target[0]-1,target[1]],[target[0]+1,target[1]],[target[0],target[1]-1],[target[0],target[1]+1]]
        .forEach(([r, c]) => { baseMaze[r][c] = 0; });
      resetPositions();
    }

    function resetPositions() {
      p1 = [1, 1];
      p2 = [ROWS - 2, COLS - 2];
      over = false;
      steps = 0;
      stepsEl.textContent = "0";
      statusEl.className = "status-badge stable";
      statusEl.textContent = "Race in progress";
      draw();
    }

    function stepPlayer(dr, dc) {
      if (over || activeTab !== "maze") return;
      const nr = p1[0] + dr, nc = p1[1] + dc;
      if (nr >= 0 && nr < ROWS && nc >= 0 && nc < COLS && baseMaze[nr][nc] === 0) {
        p1 = [nr, nc];
        steps++;
        stepsEl.textContent = String(steps);
        if (p1[0] === target[0] && p1[1] === target[1]) {
          over = true;
          statusEl.className = "status-badge stable";
          statusEl.textContent = "You win! 🎉";
          draw();
          return;
        }
      }
      // Greedy AI move matching game.py
      const candidates = [
        [p2[0] + Math.sign(target[0] - p2[0]), p2[1]],
        [p2[0], p2[1] + Math.sign(target[1] - p2[1])]
      ];
      for (const [ar, ac] of candidates) {
        if ((ar !== p2[0] || ac !== p2[1]) && baseMaze[ar][ac] === 0 && !(ar === p1[0] && ac === p1[1])) {
          p2 = [ar, ac];
          break;
        }
      }
      if (p2[0] === target[0] && p2[1] === target[1]) {
        over = true;
        statusEl.className = "status-badge unstable";
        statusEl.textContent = "AI wins! Try again.";
      }
      draw();
    }

    function draw() {
      if (!baseMaze.length) return;
      const { ctx, w, h } = fitCanvas(canvas);
      ctx.clearRect(0, 0, w, h);
      const cell = Math.min((w - 24) / COLS, (h - 42) / ROWS);
      const ox = (w - cell * COLS) / 2;
      const oy = (h - 22 - cell * ROWS) / 2;

      for (let r = 0; r < ROWS; r++) {
        for (let c = 0; c < COLS; c++) {
          ctx.fillStyle = baseMaze[r][c] ? "#1e293b" : "#0d1526";
          ctx.fillRect(ox + c * cell, oy + r * cell, cell - 1, cell - 1);
        }
      }

      // Target
      ctx.fillStyle = "#fbbf24";
      ctx.fillRect(ox + target[1] * cell + 2, oy + target[0] * cell + 2, cell - 5, cell - 5);

      // Player 1
      ctx.fillStyle = "#38bdf8";
      ctx.beginPath();
      ctx.arc(ox + (p1[1] + 0.5) * cell, oy + (p1[0] + 0.5) * cell, cell * 0.36, 0, Math.PI * 2);
      ctx.fill();

      // Player 2 (AI)
      ctx.fillStyle = "#fb7185";
      ctx.beginPath();
      ctx.arc(ox + (p2[1] + 0.5) * cell, oy + (p2[0] + 0.5) * cell, cell * 0.36, 0, Math.PI * 2);
      ctx.fill();
    }

    window.addEventListener("keydown", (e) => {
      if (activeTab !== "maze") return;
      const map = {
        ArrowUp: [-1, 0], w: [-1, 0], W: [-1, 0],
        ArrowDown: [1, 0], s: [1, 0], S: [1, 0],
        ArrowLeft: [0, -1], a: [0, -1], A: [0, -1],
        ArrowRight: [0, 1], d: [0, 1], D: [0, 1]
      };
      if (map[e.key]) {
        e.preventDefault();
        stepPlayer(map[e.key][0], map[e.key][1]);
      }
    });

    document.querySelectorAll("[data-dir]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const d = { up: [-1, 0], down: [1, 0], left: [0, -1], right: [0, 1] }[btn.dataset.dir];
        stepPlayer(d[0], d[1]);
      });
    });
    densityIn.addEventListener("input", () => { densityVal.textContent = `${densityIn.value}%`; });
    document.getElementById("maze-new").addEventListener("click", generateMaze);
    document.getElementById("maze-reset").addEventListener("click", resetPositions);

    generateMaze();
    tabHooks.maze = draw;
  })();

  window.addEventListener("resize", () => {
    if (tabHooks[activeTab]) tabHooks[activeTab]();
  });
})();

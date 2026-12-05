const TYPE_LABELS = { DIA: "Diagnostik", PGT: "Penguatan", PYN: "Pengayaan", CU: "Cek ulang" };
const TYPE_ORDER = ["DIA", "PGT", "PYN", "CU"];
const $ = (id) => document.getElementById(id);
const state = { manifest: [], activeBank: null, questions: [], visibleQuestions: [], index: 0 };

const els = {
  searchPanel: $("search-panel"), searchToggle: $("search-toggle"), searchClose: $("search-close"), searchBackdrop: $("search-backdrop"),
  phase: $("phase-filter"), grade: $("grade-filter"), subject: $("subject-filter"), indicator: $("indicator-filter"), search: $("search-filter"),
  count: $("data-count"), footer: $("footer-count"), position: $("position-label"), stage: $("stage-label"),
  progress: $("progress-fill"), prev: $("previous-button"), next: $("next-button"), typeNav: $("type-navigation"),
  concept: $("concept-card"), conceptText: $("concept-text"), conceptAfter: $("concept-after"), conceptAfterText: $("concept-after-text"),
  parent: $("parent-card"), guide: $("guide-text"), guideToggle: $("guide-toggle"),
  assessment: $("assessment-card"), assessmentToggle: $("assessment-toggle"), assessmentBody: $("assessment-body"), assessmentTitle: $("assessment-title"), assessmentContent: $("assessment-content"), assessmentScore: $("assessment-score"),
  visual: $("visual-frame"), balanceTemplate: $("balance-scale-template"), stimulusKind: $("stimulus-kind"), question: $("question-text"), category: $("category-label"), method: $("method-label"),
  activeId: $("active-indicator"), summaryTypes: $("summary-types"), summaryTotal: $("summary-total"), summaryMethods: $("summary-methods"), error: $("load-error")
};

function partsFromId(id) {
  const parts = id.split("-");
  return { subject: parts[1] || "", phase: parts[2] || "", grade: parts[3] || "" };
}

function optionsFor(select, values, firstLabel) {
  const current = select.value;
  select.replaceChildren(new Option(firstLabel, ""));
  for (const value of values) {
    const label = select.id === "phase-filter" ? `Fase ${value}`
      : select.id === "grade-filter" ? `Kelas ${value.slice(1)}`
        : select.id === "subject-filter" && value === "MTK" ? "Matematika" : value;
    select.add(new Option(label, value));
  }
  if (values.includes(current)) select.value = current;
}

const mobileSearchMedia = window.matchMedia("(max-width: 599px)");
const mobileDisclosureMedia = window.matchMedia("(max-width: 599px)");

function setDisclosure(toggle, panel, expanded) {
  toggle.setAttribute("aria-expanded", String(expanded));
  panel.hidden = !expanded;
}

function setDisclosureDefaults() {
  const expanded = !mobileDisclosureMedia.matches;
  setDisclosure(els.guideToggle, els.guide, expanded);
  setDisclosure(els.assessmentToggle, els.assessmentBody, expanded);
}

function setSearchDrawer(open, restoreFocus = true) {
  const mobile = mobileSearchMedia.matches;
  const shouldOpen = mobile && open;
  document.body.classList.toggle("search-open", shouldOpen);
  els.searchToggle.setAttribute("aria-expanded", String(shouldOpen));
  els.searchBackdrop.hidden = !shouldOpen;
  els.searchPanel.inert = mobile && !shouldOpen;

  if (shouldOpen) {
    els.searchPanel.setAttribute("aria-hidden", "false");
    els.searchPanel.setAttribute("role", "dialog");
    els.searchPanel.setAttribute("aria-modal", "true");
    els.searchClose.focus();
  } else if (mobile) {
    els.searchPanel.setAttribute("aria-hidden", "true");
    els.searchPanel.removeAttribute("role");
    els.searchPanel.removeAttribute("aria-modal");
    if (restoreFocus) els.searchToggle.focus();
  } else {
    els.searchPanel.inert = false;
    els.searchPanel.removeAttribute("aria-hidden");
    els.searchPanel.removeAttribute("role");
    els.searchPanel.removeAttribute("aria-modal");
  }
}

function trapSearchDrawerFocus(event) {
  if (event.key !== "Tab" || !document.body.classList.contains("search-open")) return;
  const focusable = [...els.searchPanel.querySelectorAll("button:not([disabled]), input:not([disabled]), select:not([disabled]), [href], [tabindex]:not([tabindex='-1'])")]
    .filter((element) => element.getClientRects().length > 0);
  if (!focusable.length) return;
  const first = focusable[0];
  const last = focusable[focusable.length - 1];
  if (event.shiftKey && document.activeElement === first) {
    event.preventDefault();
    last.focus();
  } else if (!event.shiftKey && document.activeElement === last) {
    event.preventDefault();
    first.focus();
  }
}

function fillBaseFilters() {
  const metadata = state.manifest.map((bank) => partsFromId(bank.id));
  const phases = [...new Set(metadata.map((x) => x.phase).filter(Boolean))].sort();
  const grades = [...new Set(metadata.map((x) => x.grade).filter(Boolean))].sort((a, b) => Number(a.slice(1)) - Number(b.slice(1)));
  const subjects = [...new Set(metadata.map((x) => x.subject).filter(Boolean))].sort();
  optionsFor(els.phase, phases, "Semua fase");
  optionsFor(els.grade, grades, "Semua kelas");
  optionsFor(els.subject, subjects, "Semua mapel");
}

function filteredBanks() {
  const q = els.search.value.trim().toLowerCase();
  return state.manifest.filter((bank) => {
    const meta = partsFromId(bank.id);
    return (!els.phase.value || meta.phase === els.phase.value)
      && (!els.grade.value || meta.grade === els.grade.value)
      && (!els.subject.value || meta.subject === els.subject.value)
      && (!q || bank.id.toLowerCase().includes(q));
  });
}

function updateBankChoices(keepSelection = true) {
  const available = filteredBanks();
  const previous = keepSelection ? els.indicator.value : "";
  els.indicator.replaceChildren(new Option("Pilih indikator", ""));
  for (const bank of available) els.indicator.add(new Option(bank.id, bank.id));
  if (available.some((bank) => bank.id === previous)) els.indicator.value = previous;
  else if (available.length === 1) els.indicator.value = available[0].id;
  els.count.textContent = `${available.length} indikator tersedia`;
  if (els.indicator.value) loadBank(els.indicator.value);
  else if (!state.activeBank || !available.some((bank) => bank.id === state.activeBank.id)) clearBank();
}

function clearBank() {
  state.loadRequestId = (state.loadRequestId || 0) + 1;
  state.activeBank = null;
  state.questions = [];
  state.visibleQuestions = [];
  state.index = 0;
  els.position.textContent = "Pilih indikator";
  els.stage.textContent = "—";
  els.progress.style.width = "0";
  els.prev.disabled = true;
  els.next.disabled = true;
  els.typeNav.querySelectorAll("button").forEach((b) => b.classList.remove("active"));
  els.visual.innerHTML = '<p class="empty-state">Pilih indikator untuk melihat stimulus.</p>';
  els.stimulusKind.textContent = "";
  els.question.textContent = "Soal akan tampil di sini.";
  els.activeId.textContent = "Belum dipilih";
  els.summaryTypes.textContent = "—";
  els.summaryTotal.textContent = "—";
  els.summaryMethods.textContent = "—";
  els.concept.hidden = true;
  els.conceptAfter.hidden = true;
  els.parent.hidden = true;
  els.assessment.hidden = true;
  els.assessmentContent.replaceChildren();
  els.assessmentScore.textContent = "";
  els.error.hidden = true;
}

async function loadBank(id) {
  const bank = state.manifest.find((item) => item.id === id);
  if (!bank) return clearBank();
  if (state.activeBank?.id === id && state.questions.length) return;
  const requestId = (state.loadRequestId || 0) + 1;
  state.loadRequestId = requestId;
  els.error.hidden = true;
  els.position.textContent = "Memuat soal…";
  try {
    const response = await fetch(`./${bank.file}`, { cache: "no-cache" });
    if (!response.ok) throw new Error(`Data tidak ditemukan (${response.status}).`);
    const data = await response.json();
    if (requestId !== state.loadRequestId || els.indicator.value !== id) return;
    if (!Array.isArray(data.soal)) throw new Error("Format berkas indikator tidak sesuai.");
    state.activeBank = bank;
    state.questions = data.soal;
    state.visibleQuestions = data.soal;
    state.index = 0;
    const methods = [...new Set(data.soal.map((item) => item.metode_penilaian).filter(Boolean))];
    const types = [...new Set(data.soal.map((item) => item.jenis))].sort((a, b) => TYPE_ORDER.indexOf(a) - TYPE_ORDER.indexOf(b));
    els.activeId.textContent = bank.id;
    els.summaryTypes.textContent = types.join(", ") || "—";
    els.summaryTotal.textContent = String(data.soal.length);
    els.summaryMethods.textContent = methods.join(", ") || "—";
    els.error.hidden = true;
    updateTypeButtons();
    renderQuestion();
  } catch (error) {
    if (requestId !== state.loadRequestId) return;
    clearBank();
    els.error.textContent = `Tidak dapat memuat ${id}: ${error.message}`;
    els.error.hidden = false;
  }
}

function updateTypeButtons() {
  const types = new Set(state.questions.map((question) => question.jenis));
  const activeType = state.visibleQuestions[state.index]?.jenis;
  els.typeNav.querySelectorAll("button").forEach((button) => {
    const enabled = types.has(button.dataset.type);
    button.disabled = !enabled;
    button.classList.toggle("active", enabled && button.dataset.type === activeType);
    button.setAttribute("aria-pressed", String(enabled && button.dataset.type === activeType));
  });
}

function createBalanceScale(question) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  const spec = question.spesifikasi_visual?.data || question;
  const left = String(spec.kiri ?? question.kiri ?? "");
  const right = String(spec.kanan ?? question.kanan ?? "");
  const balanced = spec.setara ?? question.setara ?? true;
  const beamAngle = balanced ? 0 : 7;
  svg.setAttribute("viewBox", "0 0 800 600");
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", `Ilustrasi neraca: ${left} di kiri dan ${right} di kanan${balanced ? ", seimbang" : ", tidak seimbang"}.`);
  svg.setAttribute("focusable", "false");

  const add = (tag, attrs = {}, text = "") => {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, String(value));
    if (text) node.textContent = text;
    svg.append(node);
    return node;
  };
  const line = (x1, y1, x2, y2, stroke, width, extra = {}) => add("line", {
    x1, y1, x2, y2, stroke, "stroke-width": width, "stroke-linecap": "round", ...extra
  });

  add("rect", { width: 800, height: 600, rx: 28, fill: "#e8f5f0" });
  add("circle", { cx: 115, cy: 100, r: 30, fill: "#fff2c9" });
  add("circle", { cx: 680, cy: 135, r: 18, fill: "#c7e9df" });
  line(95, 535, 705, 535, "#b9d9ce", 4);

  // Stand, rounded base, and bright central pivot.
  add("path", { d: "M376 204 L424 204 L458 510 L342 510 Z", fill: "#43a997", stroke: "#153f49", "stroke-width": 10, "stroke-linejoin": "round" });
  add("rect", { x: 300, y: 502, width: 200, height: 48, rx: 24, fill: "#15947e", stroke: "#153f49", "stroke-width": 10 });

  const beamY = 190;
  const rightY = beamY + beamAngle;
  line(160, beamY, 640, rightY, "#153f49", 28);
  line(160, beamY - 7, 640, rightY - 7, "#62c7e8", 12);
  add("circle", { cx: 400, cy: beamY + beamAngle / 2, r: 27, fill: "#153f49" });
  add("circle", { cx: 400, cy: beamY + beamAngle / 2, r: 14, fill: "#ffd166" });

  const pan = (leftSide, label) => {
    const shift = leftSide ? 0 : beamAngle;
    const a = leftSide ? 190 : 490;
    const b = leftSide ? 310 : 610;
    const center = leftSide ? 250 : 550;
    const y = beamY + shift;
    line(a, y + 9, a, 390, "#287f78", 8);
    line(b, y + 9, b, 390, "#287f78", 8);
    line(a, 390, leftSide ? 145 : 445, 425, "#287f78", 8);
    line(b, 390, leftSide ? 355 : 655, 425, "#287f78", 8);
    add("path", {
      d: `M${leftSide ? 120 : 420} 425 Q${center} 505 ${leftSide ? 380 : 680} 425 Z`,
      fill: "#ffd166", stroke: "#b57b1f", "stroke-width": 8, "stroke-linejoin": "round"
    });
    add("text", {
      x: center, y: 392, fill: "#153f49", "font-family": "system-ui, sans-serif",
      "font-size": label.length > 8 ? 34 : 44, "font-weight": 800,
      "text-anchor": "middle"
    }, label);
  };
  pan(true, left);
  pan(false, right);
  return svg;
}

function createGeneratedBalanceScale(question) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  const data = question.spesifikasi_visual?.data || question;
  const left = Number(data.nilai_kiri ?? data.kiri ?? question.nilai_kiri ?? question.kiri);
  const right = Number(data.nilai_kanan ?? data.kanan ?? question.nilai_kanan ?? question.kanan);
  const balanced = data.seimbang ?? data.setara ?? question.seimbang ?? question.setara ?? left === right;
  const tilt = left === right ? 0 : 33 * Math.sign(left - right);
  const leftY = 158 + tilt;
  const rightY = 158 - tilt;

  svg.setAttribute("viewBox", "0 0 800 600");
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", `Neraca dengan nilai ${left} di kiri dan ${right} di kanan${balanced ? ", seimbang" : ", tidak seimbang"}`);
  svg.setAttribute("focusable", "false");

  const add = (tag, attrs = {}, text = "") => {
    const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
    for (const [name, value] of Object.entries(attrs)) node.setAttribute(name, String(value));
    if (text) node.textContent = text;
    svg.append(node);
    return node;
  };
  const pan = (x, anchorY, value) => {
    const bottom = anchorY + 211;
    const spread = anchorY + 73;
    const center = x;
    add("path", {
      d: `M${x} ${anchorY} L${x - 92} ${spread} V${bottom} M${x} ${anchorY} L${x + 92} ${spread} V${bottom}`,
      fill: "none", stroke: "#18374b", "stroke-width": 7, "stroke-linecap": "round", "stroke-linejoin": "round"
    });
    add("path", {
      d: `M${x - 106} ${bottom} h212 q-13 42 -54 42 h-104 q-41 0 -54 -42Z`,
      fill: "#ffd16a", stroke: "#18374b", "stroke-width": 7, "stroke-linejoin": "round"
    });
    add("text", {
      x: center, y: bottom - 23, fill: "#18374b", "text-anchor": "middle",
      "font-family": "system-ui, sans-serif", "font-size": 70, "font-weight": 750
    }, String(value));
  };

  add("rect", { width: 800, height: 600, fill: "#f5fbff" });
  add("path", {
    d: "M377 500 L386 177 Q400 156 414 177 L423 500Z",
    fill: "#68d5c0", stroke: "#18374b", "stroke-width": 7, "stroke-linejoin": "round"
  });
  add("rect", { x: 300, y: 499, width: 200, height: 40, rx: 18, fill: "#30ac99", stroke: "#18374b", "stroke-width": 7 });
  pan(180, leftY, left);
  pan(620, rightY, right);
  add("line", { x1: 180, y1: leftY, x2: 620, y2: rightY, stroke: "#18374b", "stroke-width": 28, "stroke-linecap": "round" });
  add("line", { x1: 180, y1: leftY, x2: 620, y2: rightY, stroke: "#65c5f5", "stroke-width": 15, "stroke-linecap": "round" });
  add("circle", { cx: 400, cy: 158, r: 18, fill: "#ffd16a", stroke: "#18374b", "stroke-width": 7 });
  return svg;
}

function createReferenceBalanceScale(question) {
  const svg = els.balanceTemplate.content.firstElementChild.cloneNode(true);
  const data = question.spesifikasi_visual?.data || question;
  const left = String(data.kiri ?? question.kiri ?? "");
  const right = String(data.kanan ?? question.kanan ?? "");
  svg.setAttribute("aria-label", `Neraca berlengan horizontal, ${left} di kiri dan ${right} di kanan`);
  svg.querySelector("[data-balance-left]").textContent = left;
  svg.querySelector("[data-balance-right]").textContent = right;
  return svg;
}

function changeType(type) {
  if (!state.questions.length) return;
  const current = state.visibleQuestions[state.index];
  const nextQuestions = state.questions.filter((question) => question.jenis === type);
  if (!nextQuestions.length) return;
  const matchingNumber = nextQuestions.findIndex((question) => Number(question.no) === Number(current?.no));
  state.visibleQuestions = nextQuestions;
  state.index = matchingNumber >= 0 ? matchingNumber : Math.min(state.index, nextQuestions.length - 1);
  updateTypeButtons();
  renderQuestion();
}

function renderRubricAssessment(question, fallback = false) {
  const rubric = Array.isArray(question.rubrik) ? question.rubrik : [];
  els.assessment.hidden = false;
  els.assessmentTitle.textContent = fallback ? "Penilaian respons" : "Rubrik penilaian";
  els.assessmentContent.replaceChildren();
  if (fallback) {
    const note = document.createElement("p");
    note.className = "assessment-note";
    note.textContent = "Pilihan a/b/c belum tersedia pada data soal ini. Gunakan ceklis kriteria berikut untuk menilai respons.";
    els.assessmentContent.append(note);
  }
  if (!rubric.length) {
    els.assessmentScore.textContent = "Rubrik belum tersedia pada data soal.";
    return;
  }

  const list = document.createElement("ul");
  list.className = "assessment-list";
  rubric.forEach((criterion, index) => {
    const item = document.createElement("li");
    const label = document.createElement("label");
    label.className = "assessment-choice";
    const checkbox = document.createElement("input");
    checkbox.type = "checkbox";
    checkbox.name = `${question.id}-criterion-${index + 1}`;
    const text = document.createElement("span");
    text.textContent = criterion;
    checkbox.addEventListener("change", () => {
      const score = list.querySelectorAll("input[type=checkbox]:checked").length;
      const percent = Math.round((score / rubric.length) * 100);
      els.assessmentScore.textContent = `Nilai: ${score} dari ${rubric.length} (${percent}%)`;
    });
    label.append(checkbox, text);
    item.append(label);
    list.append(item);
  });
  els.assessmentContent.append(list);
  els.assessmentScore.textContent = `Nilai: 0 dari ${rubric.length} (0%)`;
}

function renderAssessment(question) {
  const method = String(question.metode_penilaian || "").trim();
  els.assessmentContent.replaceChildren();
  els.assessmentScore.textContent = "";

  if (method === "Otomatis") {
    const choices = question.pilihan;
    const keys = ["a", "b", "c"];
    if (choices && keys.every((key) => Object.prototype.hasOwnProperty.call(choices, key))) {
      els.assessment.hidden = false;
      els.assessmentTitle.textContent = "Pilihan jawaban";
      const fieldset = document.createElement("fieldset");
      fieldset.className = "assessment-options";
      fieldset.setAttribute("aria-label", "Pilih jawaban anak");
      const answer = String(question.jawaban || "").trim().toLowerCase();
      for (const key of keys) {
        const label = document.createElement("label");
        label.className = "assessment-choice";
        const radio = document.createElement("input");
        radio.type = "radio";
        radio.name = `${question.id}-answer`;
        radio.value = key;
        const letter = document.createElement("span");
        letter.className = "choice-key";
        letter.textContent = key;
        const value = document.createElement("span");
        value.textContent = String(choices[key]);
        radio.addEventListener("change", () => {
          if (!keys.includes(answer)) {
            els.assessmentScore.textContent = "Kunci jawaban belum tersedia pada data soal.";
            return;
          }
          const correct = key === answer;
          els.assessmentScore.textContent = `Nilai: ${correct ? 1 : 0} dari 1 (${correct ? 100 : 0}%) · ${correct ? "Benar" : "Belum tepat"} · Kunci: ${answer.toUpperCase()}`;
        });
        label.append(radio, letter, value);
        fieldset.append(label);
      }
      els.assessmentContent.append(fieldset);
      els.assessmentScore.textContent = keys.includes(answer)
        ? "Pilih jawaban untuk melihat nilai."
        : "Kunci jawaban belum tersedia pada data soal.";
      return;
    }
    els.assessment.hidden = false;
    els.assessmentTitle.textContent = "Pilihan jawaban";
    els.assessmentScore.textContent = "Pilihan a/b/c belum lengkap pada data soal.";
    return;
  }

  if (method === "Orang tua") {
    renderRubricAssessment(question);
    return;
  }

  els.assessment.hidden = false;
  els.assessmentTitle.textContent = "Penilaian";
  els.assessmentScore.textContent = "Metode penilaian belum tersedia atau tidak dikenal pada data soal.";
}

function renderQuestion() {
  const question = state.visibleQuestions[state.index];
  if (!question) return clearBank();
  const total = state.visibleQuestions.length;
  const position = state.index + 1;
  els.position.textContent = `Soal ${position} dari ${total}`;
  els.stage.textContent = TYPE_LABELS[question.jenis] || question.jenis || "—";
  els.progress.style.width = `${total ? position / total * 100 : 0}%`;
  els.prev.disabled = state.index === 0;
  els.next.disabled = state.index >= total - 1;
  els.stimulusKind.textContent = question.stimulus || "";
  els.question.textContent = question.pertanyaan || "";
  els.category.textContent = question.kategori_kecakapan ? `Kategori ${question.kategori_kecakapan}` : "";
  els.method.textContent = question.metode_penilaian || "";

  els.visual.replaceChildren();
  if (question.status_visual === "DISETUJUI_CHATGPT_SITES") {
    const image = document.createElement("img");
    image.alt = `Ilustrasi stimulus ${question.jenis || "soal"} ${question.no || position}`;
    image.loading = "lazy";
    image.src = `./visuals/${encodeURIComponent(question.id)}.svg`;
    image.addEventListener("error", () => {
      const fallback = document.createElement("p");
      fallback.className = "empty-state";
      fallback.textContent = "Ilustrasi hasil ChatGPT Sites belum tersedia pada build ini.";
      els.visual.replaceChildren(fallback);
    }, { once: true });
    els.visual.append(image);
  } else if (["MENUNGGU_CHATGPT_SITES", "PERLU_DITINJAU"].includes(question.status_visual)) {
    const pending = document.createElement("p");
    pending.className = "empty-state";
    pending.textContent = question.status_visual === "MENUNGGU_CHATGPT_SITES"
      ? "Ilustrasi menunggu dibuat oleh ChatGPT Sites."
      : "Ilustrasi menunggu pemeriksaan sebelum diterbitkan.";
    els.visual.append(pending);
  } else if (question.spesifikasi_visual?.template === "neraca_seimbang") {
    els.visual.append(createGeneratedBalanceScale(question));
  } else if (question.spesifikasi_visual?.template === "neraca_operasi") {
    const referenceId = "SOA-MTK-A-K1-A.1-KM02-I01-DIA-01";
    const svg = question.id === referenceId ? createReferenceBalanceScale(question) : createBalanceScale(question);
    els.visual.append(svg);
  } else {
    const image = document.createElement("img");
    image.alt = `Stimulus ${question.jenis || "soal"} ${question.no || position}`;
    image.loading = "lazy";
    image.src = `./visuals/${encodeURIComponent(question.id)}.svg`;
    image.addEventListener("error", () => {
      const fallback = document.createElement("p");
      fallback.className = "empty-state";
      fallback.textContent = question.stimulus === "Teks cerita" ? (question.teks || question.spesifikasi_visual?.data?.teks || "Stimulus teks belum tersedia.") : "Pratinjau gambar stimulus belum tersedia.";
      els.visual.replaceChildren(fallback);
    }, { once: true });
    els.visual.append(image);
  }

  const hasConcept = Boolean(question.penjelasan_konsep);
  const conceptBefore = hasConcept && question.jenis === "PGT";
  els.concept.hidden = !conceptBefore;
  els.conceptText.textContent = conceptBefore ? question.penjelasan_konsep : "";
  const conceptAfter = hasConcept && !conceptBefore;
  els.conceptAfter.hidden = !conceptAfter;
  els.conceptAfterText.textContent = conceptAfter ? question.penjelasan_konsep : "";

  els.parent.hidden = false;
  els.guide.textContent = question.panduan || "Panduan orang tua belum tersedia.";
  renderAssessment(question);
  setDisclosureDefaults();
}

els.phase.addEventListener("change", () => updateBankChoices(false));
els.grade.addEventListener("change", () => updateBankChoices(false));
els.subject.addEventListener("change", () => updateBankChoices(false));
els.search.addEventListener("input", () => updateBankChoices());
els.indicator.addEventListener("change", () => {
  loadBank(els.indicator.value);
  setSearchDrawer(false);
});
els.searchToggle.addEventListener("click", () => setSearchDrawer(true));
els.searchClose.addEventListener("click", () => setSearchDrawer(false));
els.searchBackdrop.addEventListener("click", () => setSearchDrawer(false));
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && document.body.classList.contains("search-open")) setSearchDrawer(false);
});
document.addEventListener("keydown", trapSearchDrawerFocus);
mobileSearchMedia.addEventListener("change", () => setSearchDrawer(false, false));
els.guideToggle.addEventListener("click", () => setDisclosure(els.guideToggle, els.guide, els.guide.hidden));
els.assessmentToggle.addEventListener("click", () => setDisclosure(els.assessmentToggle, els.assessmentBody, els.assessmentBody.hidden));
mobileDisclosureMedia.addEventListener("change", setDisclosureDefaults);
setDisclosureDefaults();
setSearchDrawer(false, false);
els.prev.addEventListener("click", () => { if (state.index > 0) { state.index -= 1; renderQuestion(); } });
els.next.addEventListener("click", () => { if (state.index < state.visibleQuestions.length - 1) { state.index += 1; renderQuestion(); } });
els.typeNav.addEventListener("click", (event) => {
  const button = event.target.closest("button[data-type]");
  if (button && !button.disabled) changeType(button.dataset.type);
});
fetch("./bank-manifest.json", { cache: "no-cache" })
  .then((response) => { if (!response.ok) throw new Error(`Manifest tidak ditemukan (${response.status}).`); return response.json(); })
  .then((manifest) => {
    state.manifest = manifest.indicators || [];
    fillBaseFilters();
    els.footer.textContent = `${manifest.question_count || 0} soal · ${state.manifest.length} indikator`;
    updateBankChoices(false);
  })
  .catch((error) => {
    els.count.textContent = "Data belum tersedia";
    els.error.textContent = `Bank soal tidak dapat dimuat: ${error.message}`;
    els.error.hidden = false;
  });


/* Expose Studio — Phase 1E Workflow Engine
 * Vanilla JS, no framework dependency. KI-agnostic workflow.
 */

(function () {
  "use strict";

  const state = {
    currentStep: "source",
    saveTimer: null,
    saving: false,
    exportEnabled: false,
  };
  const COLS = {
    "marin-gold": { primary_color: "#1F4E5F", secondary_color: "#C8A165" },
    "gruen-sand": { primary_color: "#3A5A40", secondary_color: "#D9A05B" },
  };

  const COPY_LABELS = {
    title: "Titel (Cover)",
    short_description: "Kurzbeschreibung",
    description: "Objektbeschreibung",
    location: "Lage",
    features_text: "Ausstattung",
    closing: "Abschlussformulierung",
  };

  /* ─── Bootstrap ─────────────────────────────────── */
  document.addEventListener("DOMContentLoaded", async () => {
    bindNav();
    bindSourceCards();
    bindSourceDetail();
    bindExport();
    await loadState();
    renderStep(state.currentStep);
  });

  /* ─── API Helpers ───────────────────────────────── */
  async function api(method, url, body) {
    const opts = { method, headers: { "Content-Type": "application/json" } };
    if (body) opts.body = JSON.stringify(body);
    const res = await fetch(url, opts);
    return res.json();
  }
  const GET = (u) => api("GET", u);
  const PUT = (u, b) => api("PUT", u, b);
  const POST = (u, b) => api("POST", u, b);

  /* ─── State Management ──────────────────────────── */
  async function loadState() {
    try {
      const data = await GET("/api/state");
      if (data && data.draft) {
        applyDraft(data.draft);
      }
      if (data && data.color_schemes) {
        Object.assign(COLS, data.color_schemes);
      }
      setSaveBadge("ok");
    } catch (e) {
      setSaveBadge("error");
      console.error("State load failed:", e);
    }
  }

  function applyDraft(draft) {
    if (!draft) return;
    if (draft.workflow_step) {
      state.currentStep = draft.workflow_step;
    }

    const objBadge = document.getElementById("object-badge");
    if (objBadge && draft.object_type && draft.city) {
      objBadge.textContent = draft.object_type + " \u00b7 " + draft.city;
    }

    if (state.currentStep === "review") {
      renderReviewFields(draft);
    }
    if (state.currentStep === "copy") {
      renderCopySlots(draft);
    }
    if (state.currentStep === "preview") {
      checkExportEligibility(draft);
    }
  }

  async function saveDraft(draftData) {
    if (state.saving) return;
    state.saving = true;
    setSaveBadge("dirty");
    try {
      await PUT("/api/state", { draft: draftData });
      setSaveBadge("ok");
    } catch (e) {
      setSaveBadge("error");
      console.error("Save failed:", e);
    }
    state.saving = false;
  }

  function setSaveBadge(status) {
    const el = document.getElementById("save-badge");
    if (!el) return;
    el.className = "badge badge-muted";
    switch (status) {
      case "ok":
        el.textContent = "Gespeichert";
        el.classList.add("badge-ok");
        break;
      case "dirty":
        el.textContent = "Speichern...";
        el.classList.add("badge-warn");
        break;
      case "error":
        el.textContent = "Fehler";
        el.classList.add("badge-err");
        break;
      default:
        el.textContent = "—";
    }
  }

  /* ─── Navigation ─────────────────────────────────── */
  function bindNav() {
    document.querySelectorAll(".step-tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        const step = tab.dataset.step;
        if (step) {
          state.currentStep = step;
          renderStep(step);
          persistStep(step);
        }
      });
    });
  }

  function renderStep(step) {
    document.querySelectorAll(".step-panel").forEach((p) => p.classList.remove("active"));
    document.querySelectorAll(".step-tab").forEach((t) => t.classList.remove("active"));
    const panel = document.getElementById("step-" + step);
    if (panel) panel.classList.add("active");
    const tab = document.querySelector(`.step-tab[data-step="${step}"]`);
    if (tab) tab.classList.add("active");

    if (step === "review") {
      loadReviewPanel();
    }
    if (step === "copy") {
      loadCopyPanel();
    }
    if (step === "preview") {
      refreshPreview("preview-frame");
      loadExportPanel();
    }
  }

  async function persistStep(step) {
    try {
      const state = await GET("/api/state");
      state.draft.workflow_step = step;
      await PUT("/api/state", { draft: state.draft });
    } catch (e) { /* non-critical */ }
  }

  /* ─── Source Cards ───────────────────────────────── */
  function bindSourceCards() {
    document.querySelectorAll(".source-card").forEach((card) => {
      card.addEventListener("click", () => {
        const sourceType = card.dataset.source;
        selectSource(sourceType, card);
      });
    });
  }

  function selectSource(sourceType, cardEl) {
    document.querySelectorAll(".source-card").forEach((c) => c.classList.remove("selected"));
    if (cardEl) cardEl.classList.add("selected");

    const detail = document.getElementById("source-detail");
    detail.classList.remove("hidden");
    detail.innerHTML = "";

    if (sourceType === "manual") {
      detail.innerHTML =
        '<p class="muted">Manuelle Eingabe aktiviert. Wechseln Sie zu Schritt 2, um die Objektdaten direkt auszufüllen.</p>' +
        '<button class="btn btn-primary mt-2" id="confirm-manual">Daten manuell eingeben</button>';
      bindManualSource();
    } else if (sourceType === "text") {
      detail.innerHTML =
        '<label class="field" style="display:flex;flex-direction:column;gap:4px"><span style="font-size:11px;text-transform:uppercase;color:var(--color-text-muted)">Freitext</span>' +
        '<textarea id="source-text-input" placeholder="Fügen Sie Ihren Exposé-Text ein..."></textarea></label>' +
        '<button class="btn btn-primary mt-2" id="confirm-text">Text extrahieren</button>';
      bindTextSource();
    } else if (sourceType === "json") {
      detail.innerHTML =
        '<label class="field" style="display:flex;flex-direction:column;gap:4px"><span style="font-size:11px;text-transform:uppercase;color:var(--color-text-muted)">JSON-Daten</span>' +
        '<textarea id="source-json-input" placeholder=\'{"object_type":"Eigentumswohnung","city":"Berlin",...}\'></textarea></label>' +
        '<button class="btn btn-primary mt-2" id="confirm-json">JSON importieren</button>';
      bindJsonSource();
    } else if (sourceType === "simulated_pdf") {
      detail.innerHTML =
        '<p class="muted"><strong>Simulation:</strong> Bauträger-Prospekt (Szenario: Rebranding Hamburg)</p>' +
        '<p class="text-sm muted">Die Extraktion simuliert eine KI-gestützte Datenübernahme aus einer Fremdunterlage. Zwei Konflikte werden erkannt (Bezirk mit Fremdmarke, Wohnfläche).</p>' +
        '<button class="btn btn-primary mt-2" id="confirm-pdf">Daten aus Fremdunterlage extrahieren</button>';
      bindPdfSource();
    }
  }

  function bindSourceDetail() {
    // Manual source has no special handling beyond what selectSource does
  }

  function bindManualSource() {
    setTimeout(() => {
      const btn = document.getElementById("confirm-manual");
      if (btn) btn.addEventListener("click", async () => {
        await POST("/api/source/select", { source_type: "manual", label: "Manuelle Eingabe" });
        state.currentStep = "review";
        renderStep("review");
        persistStep("review");
      });
    }, 50);
  }

  function bindTextSource() {
    setTimeout(() => {
      const btn = document.getElementById("confirm-text");
      if (btn) btn.addEventListener("click", async () => {
        const textarea = document.getElementById("source-text-input");
        const content = textarea ? textarea.value : "";
        const result = await POST("/api/source/extract", {
          source_type: "text",
          label: "Freitext",
          content: content,
        });
        state.currentStep = "review";
        renderStep("review");
        persistStep("review");
      });
    }, 50);
  }

  function bindJsonSource() {
    setTimeout(() => {
      const btn = document.getElementById("confirm-json");
      if (btn) btn.addEventListener("click", async () => {
        const textarea = document.getElementById("source-json-input");
        const content = textarea ? textarea.value : "{}";
        const result = await POST("/api/source/extract", {
          source_type: "json",
          label: "JSON-Import",
          content: content,
        });
        state.currentStep = "review";
        renderStep("review");
        persistStep("review");
      });
    }, 50);
  }

  function bindPdfSource() {
    setTimeout(() => {
      const btn = document.getElementById("confirm-pdf");
      if (btn) btn.addEventListener("click", async () => {
        btn.disabled = true;
        btn.textContent = "Extrahiere...";
        const result = await POST("/api/source/extract", {
          source_type: "simulated_pdf",
          label: "Fremdunterlage (Bauträger)",
          content: "",
        });
        btn.disabled = false;
        btn.textContent = "Daten aus Fremdunterlage extrahieren";
        state.currentStep = "review";
        renderStep("review");
        persistStep("review");
      });
    }, 50);
  }

  /* ─── Review Panel ────────────────────────────────── */
  async function loadReviewPanel() {
    const data = await GET("/api/state");
    renderReviewFields(data.draft);
  }

  function renderReviewFields(draft) {
    const container = document.getElementById("review-fields");
    if (!container) return;

    const extraction = draft && draft.extraction;
    const statusBar = document.getElementById("extraction-status");

    if (!extraction || !extraction.fields || extraction.fields.length === 0) {
      statusBar.classList.add("hidden");
      container.innerHTML =
        '<p class="muted">Keine extrahierten Daten. Wählen Sie eine Quelle in Schritt 1 oder füllen Sie die Felder direkt aus.</p>' +
        '<div id="review-manual-form" class="mt-2"></div>';
      renderManualForm(draft);
      return;
    }

    statusBar.classList.remove("hidden");
    statusBar.innerHTML =
      '<span class="badge badge-info">Quelle: ' +
      escapeHtml(extraction.provider || "mock") +
      "</span> " +
      '<span class="badge badge-info">Modell: ' +
      escapeHtml(extraction.model || "mock-ai-v1") +
      "</span> " +
      '<span class="badge badge-info">Felder: ' +
      extraction.fields.length +
      "</span>";

    let html = "";
    for (const field of extraction.fields) {
      html += renderFieldCard(field);
    }
    container.innerHTML = html;
    bindConflictRadios();

    // Also show a manual form for fields not extracted
    if (!extraction.fields.some((f) => f.field_path === "title")) {
      container.innerHTML += '<div id="review-manual-form" class="mt-2"></div>';
      setTimeout(() => renderManualForm(draft), 50);
    }
  }

  function renderFieldCard(field) {
    const status = field.status || "empty";
    const labelMap = {
      object_type: "Objektart",
      marketing_type: "Vermarktungsart",
      street: "Straße",
      zip_code: "PLZ",
      city: "Ort",
      district: "Bezirk",
      price_eur: "Kaufpreis (EUR)",
      living_area_m2: "Wohnfläche (m²)",
      rooms: "Zimmer",
      year_built: "Baujahr",
      floor: "Etage",
      condition: "Zustand",
      "energy.class": "Energieklasse",
      "energy.demand": "Energiebedarf (kWh/m²a)",
      "energy.carrier": "Energieträger",
      features: "Ausstattung",
    };
    const label = labelMap[field.field_path] || field.field_path;
    const value = field.value || "(leer)";
    const sourceInfo =
      field.source_page && field.source_id
        ? field.source_id + ", S. " + field.source_page
        : field.source_id || "";

    let html =
      '<div class="field-card" data-field="' + escapeHtml(field.field_path) + '">';
    html +=
      '<div class="field-card-header"><span class="field-card-label">' +
      escapeHtml(label) +
      '</span><span class="field-card-status ' +
      status +
      '">' +
      status +
      "</span></div>";
    html +=
      '<div class="field-card-value">' + escapeHtml(String(value)) + "</div>";
    if (sourceInfo || (field.confidence && field.confidence > 0)) {
      html +=
        '<div class="field-card-source">' +
        (sourceInfo ? "<span>Quelle:</span> " + escapeHtml(sourceInfo) + " " : "") +
        (field.confidence && field.confidence > 0
          ? "<span>Konfidenz:</span> " + Math.round(field.confidence * 100) + "%"
          : "") +
        "</div>";
    }

    if (field.conflicts && field.conflicts.length > 0) {
      html +=
        '<div class="field-card-conflict"><div class="field-card-conflict-title">Konflikt — mehrere Werte gefunden:</div>';
      for (let i = 0; i < field.conflicts.length; i++) {
        const c = field.conflicts[i];
        html +=
          '<label class="conflict-option">' +
          '<input type="radio" name="conflict-' +
          escapeHtml(field.field_path) +
          '" value="' +
          escapeHtml(c.value || "") +
          '" data-field="' +
          escapeHtml(field.field_path) +
          '" ' +
          (i === 0 ? "checked" : "") +
          "> " +
          escapeHtml(c.value || "") +
          ' <span class="conflict-source">' +
          escapeHtml(c.source_page || c.source_excerpt || "") +
          "</span></label>";
      }
      html +=
        '<button class="btn btn-sm btn-accent mt-2 confirm-btn" data-field="' +
        escapeHtml(field.field_path) +
        '">Wert bestätigen</button></div>';
    } else if (field.user_confirmed) {
      html +=
        '<div style="margin-top:6px;font-size:11px;color:var(--color-success)">&#10003; Bestätigt</div>';
    }

    if (!field.user_confirmed && (!field.conflicts || field.conflicts.length === 0)) {
      html +=
        '<button class="btn btn-sm btn-accent mt-2 confirm-btn" data-field="' +
        escapeHtml(field.field_path) +
        '">Bestätigen</button>';
    }
    html += "</div>";
    return html;
  }

  function bindConflictRadios() {
    document.querySelectorAll(".confirm-btn").forEach((btn) => {
      btn.addEventListener("click", async function () {
        const fieldPath = this.dataset.field;
        const radio = document.querySelector(
          'input[name="conflict-' + CSS.escape(fieldPath) + '"]:checked'
        );
        const selectedValue = radio ? radio.value : "";
        btn.disabled = true;
        btn.textContent = "Bestätige...";
        await POST("/api/field/confirm", {
          field_path: fieldPath,
          selected_value: selectedValue,
        });
        await loadReviewPanel();
      });
    });
  }

  function renderManualForm(draft) {
    const container = document.getElementById("review-manual-form");
    if (!container) return;
    const fields = [
      ["title", "Titel", draft.title],
      ["street", "Straße", draft.street],
      ["zip_code", "PLZ", draft.zip_code],
      ["city", "Ort", draft.city],
      ["district", "Bezirk", draft.district],
      ["price_eur", "Kaufpreis", String(draft.price_eur || "")],
      ["living_area_m2", "Wohnfläche", String(draft.living_area_m2 || "")],
      ["rooms", "Zimmer", String(draft.rooms || "")],
    ];
    let html = '<h3 style="font-size:14px;margin-bottom:8px;">Manuelle Eingabe</h3>';
    for (const [key, label, val] of fields) {
      html +=
        '<label style="display:flex;align-items:center;gap:8px;margin-bottom:6px;font-size:12px">' +
        '<span style="min-width:100px">' + label + '</span>' +
        '<input type="text" class="manual-field" data-manual-field="' +
        key +
        '" value="' +
        escapeHtml(val) +
        '" style="flex:1;padding:5px 8px;border:1px solid var(--color-border);border-radius:var(--radius-sm);font-size:13px;"></label>';
    }
    html +=
      '<button class="btn btn-sm btn-primary mt-2" id="save-manual-btn">Übernehmen</button>';
    container.innerHTML = html;

    const saveBtn = document.getElementById("save-manual-btn");
    if (saveBtn) {
      saveBtn.addEventListener("click", async () => {
        const state = await GET("/api/state");
        const draft = state.draft;
        document.querySelectorAll(".manual-field").forEach((input) => {
          const key = input.dataset.manualField;
          if (input.value !== undefined && input.value !== null) {
            setNested(draft, key, input.value);
          }
        });
        await PUT("/api/state", { draft });
        refreshPreview("review-frame");
      });
    }
  }

  /* ─── Copy Panel ──────────────────────────────────── */
  async function loadCopyPanel() {
    const data = await GET("/api/state");
    renderCopySlots(data.draft);
  }

  function renderCopySlots(draft) {
    const container = document.getElementById("copy-slots");
    if (!container) return;

    const slots = draft.copy_slots || [];
    const slotIds = ["title", "short_description", "description", "location", "features_text", "closing"];

    let html = "";
    for (const sid of slotIds) {
      const existing = slots.find((s) => s.slot_id === sid);
      const label = COPY_LABELS[sid] || sid;
      html += renderCopySlot(sid, label, existing, draft);
    }
    container.innerHTML = html;
    bindCopyButtons();
  }

  function renderCopySlot(slotId, label, slotData, draft) {
    const status = slotData ? slotData.status || "empty" : "empty";
    const text = slotData
      ? slotData.user_edited_text || slotData.generated_text || ""
      : "";
    const prov =
      slotData && slotData.provider
        ? slotData.provider + " / " + (slotData.model || "") + " / " + (slotData.prompt_version || "")
        : "";

    let statusBadge = '<span class="badge badge-muted">leer</span>';
    if (status === "suggested") statusBadge = '<span class="badge badge-info">Vorschlag</span>';
    if (status === "confirmed") statusBadge = '<span class="badge badge-ok">Übernommen</span>';
    if (status === "rejected") statusBadge = '<span class="badge badge-warn">Verworfen</span>';

    return (
      '<div class="copy-slot" data-slot="' +
      escapeHtml(slotId) +
      '">' +
      '<div class="copy-slot-header"><span class="copy-slot-label">' +
      escapeHtml(label) +
      "</span>" +
      statusBadge +
      "</div>" +
      '<div class="copy-slot-text" contenteditable="' +
      (status === "confirmed" ? "true" : "false") +
      '" id="copy-text-' +
      escapeHtml(slotId) +
      '">' +
      escapeHtml(text) +
      "</div>" +
      '<div class="copy-slot-actions">' +
      '<button class="btn btn-sm btn-accent copy-gen-btn" data-slot="' +
      escapeHtml(slotId) +
      '">Vorschlag erzeugen</button>' +
      '<button class="btn btn-sm btn-primary copy-confirm-btn" data-slot="' +
      escapeHtml(slotId) +
      '"' +
      (status === "suggested" ? "" : ' style="display:none"') +
      ">Übernehmen</button>" +
      '<button class="btn btn-sm btn-ghost copy-edit-btn" data-slot="' +
      escapeHtml(slotId) +
      '"' +
      (status === "confirmed" ? "" : ' style="display:none"') +
      ">Bearbeiten</button>" +
      '<button class="btn btn-sm btn-ghost copy-reject-btn" data-slot="' +
      escapeHtml(slotId) +
      '"' +
      (status === "suggested" ? "" : ' style="display:none"') +
      ">Verwerfen</button>" +
      "</div>" +
      (prov
        ? '<div class="copy-slot-provenance">' + escapeHtml(prov) + "</div>"
        : "") +
      "</div>"
    );
  }

  function bindCopyButtons() {
    document.querySelectorAll(".copy-gen-btn").forEach((btn) => {
      btn.addEventListener("click", async function () {
        const slotId = this.dataset.slot;
        btn.disabled = true;
        btn.textContent = "Generiere...";
        await POST("/api/copy/generate", { slot_id: slotId });
        const data = await GET("/api/state");
        renderCopySlots(data.draft);
      });
    });

    document.querySelectorAll(".copy-confirm-btn").forEach((btn) => {
      btn.addEventListener("click", async function () {
        const slotId = this.dataset.slot;
        const textEl = document.getElementById("copy-text-" + slotId);
        const editedText = textEl ? textEl.textContent : null;
        await POST("/api/copy/confirm", {
          slot_id: slotId,
          edited_text: editedText,
        });
        const data = await GET("/api/state");
        renderCopySlots(data.draft);
      });
    });

    document.querySelectorAll(".copy-edit-btn").forEach((btn) => {
      btn.addEventListener("click", async function () {
        const slotId = this.dataset.slot;
        const textEl = document.getElementById("copy-text-" + slotId);
        if (textEl) {
          textEl.contentEditable = "true";
          textEl.focus();
          this.textContent = "Speichern";
          this.classList.remove("btn-ghost");
          this.classList.add("btn-accent");
          this.classList.remove("copy-edit-btn");
          this.classList.add("copy-save-btn");
          bindSaveEditButton(this, slotId);
        }
      });
    });

    document.querySelectorAll(".copy-reject-btn").forEach((btn) => {
      btn.addEventListener("click", async function () {
        const slotId = this.dataset.slot;
        await POST("/api/copy/reject", { slot_id: slotId });
        const data = await GET("/api/state");
        renderCopySlots(data.draft);
      });
    });
  }

  function bindSaveEditButton(btn, slotId) {
    btn.addEventListener("click", async function () {
      const textEl = document.getElementById("copy-text-" + slotId);
      const editedText = textEl ? textEl.textContent : "";
      await POST("/api/copy/confirm", {
        slot_id: slotId,
        edited_text: editedText,
      });
      const data = await GET("/api/state");
      renderCopySlots(data.draft);
    });
  }

  /* ─── Export ──────────────────────────────────────── */
  function bindExport() {
    const btn = document.getElementById("export-btn-main");
    if (btn) {
      btn.addEventListener("click", async () => {
        btn.disabled = true;
        btn.textContent = "Exportiere PDF...";
        try {
          const res = await POST("/api/export");
          if (res.ok) {
            const resultDiv = document.getElementById("export-result");
            resultDiv.classList.remove("hidden");
            resultDiv.innerHTML =
              '<p>PDF erfolgreich exportiert.</p>' +
              (res.pdf_url
                ? '<a href="' +
                  res.pdf_url +
                  '" target="_blank">PDF öffnen</a>'
                : "") +
              '<p class="text-sm muted">Hash: ' +
              (res.pdf_hash || "—").substring(0, 16) +
              "...</p>";
            refreshPreview("preview-frame");
          } else {
            handleExportError(res);
          }
        } catch (e) {
          alert("Export fehlgeschlagen: " + e.message);
        }
        btn.disabled = false;
        btn.textContent = "PDF exportieren";
        await loadExportPanel();
      });
    }
  }

  function handleExportError(res) {
    const reason = document.getElementById("export-block-reason");
    if (!reason) return;
    reason.classList.remove("hidden");
    if (res.issues && res.issues.length > 0) {
      const msgs = res.issues
        .filter((i) => i.level === "error" || i.severity === "error")
        .map((i) => i.message)
        .join("; ");
      reason.textContent = "Export blockiert: " + (msgs || "Unbekannte Validierungsfehler");
    } else {
      reason.textContent = "Export blockiert: " + (res.detail || "Unbekannter Fehler");
    }
  }

  async function loadExportPanel() {
    await checkExportEligibility();
  }

  async function checkExportEligibility(draftOverride) {
    let draft = draftOverride;
    if (!draft) {
      try {
        const data = await GET("/api/state");
        draft = data.draft;
      } catch (e) {
        return;
      }
    }

    const btn = document.getElementById("export-btn-main");
    const reason = document.getElementById("export-block-reason");

    if (!btn || !reason) return;

    let blocked = false;
    let reasons = [];

    // Check for unconfirmed conflicts
    if (draft.extraction && draft.extraction.fields) {
      for (const f of draft.extraction.fields) {
        if (f.conflicts && f.conflicts.length > 0 && !f.user_confirmed) {
          blocked = true;
          reasons.push(
            "Offener Konflikt bei: " +
              (f.field_path || "unbekannt")
          );
        }
      }
    }

    // Check required contact fields
    if (!draft.contact || !draft.contact.email || !draft.contact.phone) {
      blocked = true;
      reasons.push("Kontaktdaten unvollständig (E-Mail und Telefon erforderlich)");
    }

    if (blocked) {
      btn.disabled = true;
      reason.classList.remove("hidden");
      reason.textContent =
        "Export blockiert: " + reasons.join("; ");
    } else {
      btn.disabled = false;
      reason.classList.add("hidden");
    }
  }

  /* ─── Preview ─────────────────────────────────────── */
  function refreshPreview(frameId) {
    const frame = document.getElementById(frameId);
    if (frame) {
      frame.src = "/preview/expose.html?v=" + Date.now();
    }
  }
  document.addEventListener("DOMContentLoaded", () => {
    const refreshBtn = document.getElementById("refresh-preview-btn");
    if (refreshBtn) {
      refreshBtn.addEventListener("click", () =>
        refreshPreview("review-frame")
      );
    }
  });

  /* ─── Helpers ─────────────────────────────────────── */
  function escapeHtml(str) {
    if (typeof str !== "string") return "";
    return str
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function setNested(obj, path, value) {
    const keys = path.split(".");
    let current = obj;
    for (let i = 0; i < keys.length - 1; i++) {
      if (!current[keys[i]]) current[keys[i]] = {};
      current = current[keys[i]];
    }
    const lastKey = keys[keys.length - 1];
    if (value !== undefined && value !== null) {
      const num = Number(value);
      if (!isNaN(num) && value !== "") {
        current[lastKey] = num;
      } else {
        current[lastKey] = value;
      }
    }
  }
})();

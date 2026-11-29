(() => {
  "use strict";

  const state = {
    activeProduct: null,
    catalog: [],
    orders: [],
    poster: null,
    rescuePlan: null,
    ttsEnabled: true,
    recognition: null,
    recognitionLang: null,
    recognitionManualStop: false,
    buyerRecognition: null,
    buyerManualStop: false,
    sessionId: "buyer-" + Math.random().toString(36).slice(2, 10),
    pendingChatRequest: false,
    pendingOrderRequest: false,
    lastReadbackText: "",
    solutionExtracted: null,
  };

  const els = {
    ttsToggleBtn: document.getElementById("ttsToggleBtn"),
    listeningIndicator: document.getElementById("listeningIndicator"),
    listeningText: document.getElementById("listeningText"),
    speakTamilBtn: document.getElementById("speakTamilBtn"),
    speakHindiBtn: document.getElementById("speakHindiBtn"),
    speakEnBtn: document.getElementById("speakEnBtn"),
    stopMicBtn: document.getElementById("stopMicBtn"),
    voiceCompatNotice: document.getElementById("voiceCompatNotice"),
    vendorTranscriptInput: document.getElementById("vendorTranscriptInput"),
    parseTranscriptBtn: document.getElementById("parseTranscriptBtn"),
    draftPanel: document.getElementById("draftPanel"),
    draftPrompt: document.getElementById("draftPrompt"),
    readbackBtn: document.getElementById("readbackBtn"),
    confidenceBadge: document.getElementById("confidenceBadge"),
    ambiguityBox: document.getElementById("ambiguityBox"),
    ambiguityList: document.getElementById("ambiguityList"),
    confirmInventoryForm: document.getElementById("confirmInventoryForm"),
    draftVendorName: document.getElementById("draftVendorName"),
    draftProductName: document.getElementById("draftProductName"),
    draftQuantity: document.getElementById("draftQuantity"),
    draftUnit: document.getElementById("draftUnit"),
    draftListedPrice: document.getElementById("draftListedPrice"),
    draftMinPrice: document.getElementById("draftMinPrice"),
    draftAvailability: document.getElementById("draftAvailability"),
    draftDelivery: document.getElementById("draftDelivery"),
    draftOriginalTranscript: document.getElementById("draftOriginalTranscript"),
    confirmPublishBtn: document.getElementById("confirmPublishBtn"),
    rejectDraftBtn: document.getElementById("rejectDraftBtn"),
    storeAvailabilityBadge: document.getElementById("storeAvailabilityBadge"),
    storeVendorName: document.getElementById("storeVendorName"),
    storeUpdatedAt: document.getElementById("storeUpdatedAt"),
    storeProductName: document.getElementById("storeProductName"),
    storePromoBanner: document.getElementById("storePromoBanner"),
    storePrice: document.getElementById("storePrice"),
    storeOriginalPrice: document.getElementById("storeOriginalPrice"),
    storeFloorHint: document.getElementById("storeFloorHint"),
    storeStock: document.getElementById("storeStock"),
    storeUnit: document.getElementById("storeUnit"),
    storeDeliveryInfo: document.getElementById("storeDeliveryInfo"),
    storeOrderNowBtn: document.getElementById("storeOrderNowBtn"),
    storeQuickBuyOneBtn: document.getElementById("storeQuickBuyOneBtn"),
    catalogList: document.getElementById("catalogList"),
    posterCanvas: document.getElementById("posterCanvas"),
    downloadPosterBtn: document.getElementById("downloadPosterBtn"),
    posterOrderUrl: document.getElementById("posterOrderUrl"),
    buyerMicEnBtn: document.getElementById("buyerMicEnBtn"),
    buyerMicTaBtn: document.getElementById("buyerMicTaBtn"),
    chatFeed: document.getElementById("chatFeed"),
    buyerChatForm: document.getElementById("buyerChatForm"),
    buyerNameInput: document.getElementById("buyerNameInput"),
    buyerMessageInput: document.getElementById("buyerMessageInput"),
    sendBuyerMsgBtn: document.getElementById("sendBuyerMsgBtn"),
    orderCountBadge: document.getElementById("orderCountBadge"),
    ordersList: document.getElementById("ordersList"),
    triggerDeadHourBtn: document.getElementById("triggerDeadHourBtn"),
    clearDeadHourBtn: document.getElementById("clearDeadHourBtn"),
    rescuePanel: document.getElementById("rescuePanel"),
    rescueIdleText: document.getElementById("rescueIdleText"),
    rescueOrdersLastHour: document.getElementById("rescueOrdersLastHour"),
    rescueDiscountPct: document.getElementById("rescueDiscountPct"),
    rescuePriceImpact: document.getElementById("rescuePriceImpact"),
    rescueMarginBuffer: document.getElementById("rescueMarginBuffer"),
    rescueExplanation: document.getElementById("rescueExplanation"),
    rescueCampaignText: document.getElementById("rescueCampaignText"),
    approveRescueBtn: document.getElementById("approveRescueBtn"),
    dismissRescueBtn: document.getElementById("dismissRescueBtn"),
    toastContainer: document.getElementById("toastContainer"),
    solutionTranscriptText: document.getElementById("solutionTranscriptText"),
    solutionRunExtractBtn: document.getElementById("solutionRunExtractBtn"),
    solutionPublishBtn: document.getElementById("solutionPublishBtn"),
    solExtProduct: document.getElementById("solExtProduct"),
    solExtQty: document.getElementById("solExtQty"),
    solExtPrice: document.getElementById("solExtPrice"),
    solExtStatus: document.getElementById("solExtStatus"),
    solMiniBadge: document.getElementById("solMiniBadge"),
    solMiniTitle: document.getElementById("solMiniTitle"),
    solMiniSub: document.getElementById("solMiniSub"),
  };

  function showToast(message, isError = false) {
    const node = document.createElement("div");
    node.className = isError ? "toast error" : "toast";
    node.textContent = message;
    els.toastContainer.appendChild(node);
    setTimeout(() => node.remove(), 3800);
  }

  function formatINR(val) {
    const num = Number(val);
    if (!Number.isFinite(num)) return "₹0";
    return Number.isInteger(num) ? `₹${num}` : `₹${num.toFixed(2)}`;
  }

  function playOrderChime() {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    try {
      const ctx = new AudioCtx();
      const now = ctx.currentTime;
      [587.33, 880].forEach((freq, idx) => {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = "sine";
        osc.frequency.value = freq;
        gain.gain.setValueAtTime(0.001, now + idx * 0.14);
        gain.gain.exponentialRampToValueAtTime(0.14, now + idx * 0.14 + 0.03);
        gain.gain.exponentialRampToValueAtTime(0.001, now + idx * 0.14 + 0.28);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(now + idx * 0.14);
        osc.stop(now + idx * 0.14 + 0.3);
      });
    } catch (_) {}
  }

  function speakText(text, lang = "en-IN") {
    if (!state.ttsEnabled || !("speechSynthesis" in window) || !text) return;
    try {
      window.speechSynthesis.cancel();
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.lang = lang;
      utterance.rate = 1.0;
      window.speechSynthesis.speak(utterance);
    } catch (_) {}
  }

  async function apiRequest(url, options = {}) {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    const contentType = res.headers.get("content-type") || "";
    const data = contentType.includes("application/json") ? await res.json() : await res.text();
    if (!res.ok) {
      const detail = typeof data === "object" && data && data.detail ? data.detail : `Request failed (${res.status})`;
      throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
    }
    return data;
  }

  function checkSpeechSupport() {
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRec) {
      els.voiceCompatNotice.classList.remove("hidden");
      els.voiceCompatNotice.textContent =
        "Browser Web Speech API is unavailable in this browser. Use the Sample Utterance chips or Manual Text Fallback below — full extraction works identically.";
      els.speakTamilBtn.disabled = true;
      if (els.speakHindiBtn) els.speakHindiBtn.disabled = true;
      els.speakEnBtn.disabled = true;
      els.buyerMicEnBtn.disabled = true;
      els.buyerMicTaBtn.disabled = true;
      return null;
    }
    return SpeechRec;
  }

  function setListeningState(active, label) {
    els.listeningIndicator.dataset.state = active ? "listening" : "idle";
    els.listeningText.textContent = label;
    els.stopMicBtn.classList.toggle("hidden", !active);
  }

  function detachRecognition(rec) {
    if (!rec) return;
    rec.onstart = null;
    rec.onresult = null;
    rec.onerror = null;
    rec.onend = null;
  }

  async function ensureMicAccess() {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      return;
    }
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    stream.getTracks().forEach((track) => track.stop());
  }

  function showVoiceNotice(message) {
    els.voiceCompatNotice.classList.remove("hidden");
    els.voiceCompatNotice.textContent = message;
  }

  function clearVoiceNotice() {
    els.voiceCompatNotice.classList.add("hidden");
    els.voiceCompatNotice.textContent = "";
  }

  function handleSpeechError(errorCode, contextLabel) {
    if (errorCode === "aborted") {
      const hostHint =
        window.location.hostname === "127.0.0.1"
          ? " Try opening http://localhost:8000 in Google Chrome or Microsoft Edge."
          : " Open http://localhost:8000 in Google Chrome or Microsoft Edge (embedded IDE previews and some browsers block Web Speech).";
      const msg =
        `${contextLabel} speech capture was aborted by the browser.` +
        hostHint +
        " You can also click the transcript box and press Win + H (Windows Voice Typing) or use the sample buttons.";
      showVoiceNotice(msg);
      showToast("Browser aborted Web Speech — see guidance above or use Win+H / text fallback.", true);
      els.vendorTranscriptInput.focus();
      return;
    }

    const errMap = {
      "not-allowed": "Microphone permission denied. Allow microphone access in your browser site settings, or type in the fallback box.",
      "service-not-allowed": "Speech recognition service is disabled in this browser. Open http://localhost:8000 in Chrome or Edge, or use text / Win+H dictation.",
      "network": "Browser speech recognition could not reach its speech service. Check network or use Chrome/Edge, Win+H voice typing, or text fallback.",
      "no-speech": "No speech detected. Speak closer to the microphone or try a sample utterance.",
      "audio-capture": "No working microphone found on this device. Use manual text or sample buttons.",
    };
    const friendly = errMap[errorCode] || `${contextLabel} voice error: ${errorCode}`;
    showVoiceNotice(friendly);
    showToast(friendly, true);
  }

  async function startVendorVoice(lang) {
    const SpeechRec = checkSpeechSupport();
    if (!SpeechRec) return;

    const wasSameLang = state.recognition && state.recognitionLang === lang;
    if (state.recognition) {
      const prev = state.recognition;
      state.recognition = null;
      state.recognitionLang = null;
      state.recognitionManualStop = true;
      detachRecognition(prev);
      try { prev.abort(); } catch (_) {}
      setListeningState(false, "Mic Ready");
      if (wasSameLang) return;
      await new Promise((resolve) => setTimeout(resolve, 150));
    }

    if ("speechSynthesis" in window && window.speechSynthesis.speaking) {
      window.speechSynthesis.cancel();
      await new Promise((resolve) => setTimeout(resolve, 150));
    }

    clearVoiceNotice();
    setListeningState(true, `Requesting mic (${lang})...`);

    try {
      await ensureMicAccess();
    } catch (permErr) {
      setListeningState(false, "Mic Ready");
      const code = permErr && permErr.name === "NotFoundError" ? "audio-capture" : "not-allowed";
      handleSpeechError(code, "Vendor");
      return;
    }

    const rec = new SpeechRec();
    rec.lang = lang;
    rec.interimResults = true;
    rec.continuous = false;
    rec.maxAlternatives = 1;
    state.recognition = rec;
    state.recognitionLang = lang;
    state.recognitionManualStop = false;

    let finalTranscript = "";
    let gotResult = false;

    rec.onstart = () => {
      if (state.recognition !== rec) return;
      setListeningState(true, `Listening (${lang})... Speak now`);
    };

    rec.onresult = (event) => {
      if (state.recognition !== rec) return;
      gotResult = true;
      let interim = "";
      for (let i = event.resultIndex; i < event.results.length; i++) {
        const piece = event.results[i][0].transcript;
        if (event.results[i].isFinal) {
          finalTranscript += piece + " ";
        } else {
          interim += piece;
        }
      }
      els.vendorTranscriptInput.value = (finalTranscript + interim).trim();
    };

    rec.onerror = (event) => {
      if (state.recognition !== rec) return;
      const wasManual = state.recognitionManualStop;
      state.recognition = null;
      state.recognitionLang = null;
      setListeningState(false, "Mic Ready");
      if (wasManual && event.error === "aborted") return;
      handleSpeechError(event.error, "Vendor");
    };

    rec.onend = () => {
      if (state.recognition !== rec) return;
      const wasManual = state.recognitionManualStop;
      state.recognition = null;
      state.recognitionLang = null;
      setListeningState(false, "Mic Ready");
      const text = els.vendorTranscriptInput.value.trim();
      if (text && (gotResult || !wasManual)) {
        parseVendorTranscript(text, lang);
      }
    };

    try {
      rec.start();
    } catch (err) {
      state.recognition = null;
      state.recognitionLang = null;
      setListeningState(false, "Mic Ready");
      showToast("Unable to start microphone: " + err.message, true);
    }
  }

  async function startBuyerVoice(lang) {
    const SpeechRec = checkSpeechSupport();
    if (!SpeechRec) return;

    if (state.buyerRecognition) {
      const prev = state.buyerRecognition;
      state.buyerRecognition = null;
      state.buyerManualStop = true;
      detachRecognition(prev);
      try { prev.abort(); } catch (_) {}
      await new Promise((resolve) => setTimeout(resolve, 150));
    }

    if ("speechSynthesis" in window && window.speechSynthesis.speaking) {
      window.speechSynthesis.cancel();
      await new Promise((resolve) => setTimeout(resolve, 150));
    }

    try {
      await ensureMicAccess();
    } catch (permErr) {
      const code = permErr && permErr.name === "NotFoundError" ? "audio-capture" : "not-allowed";
      handleSpeechError(code, "Buyer");
      return;
    }

    const rec = new SpeechRec();
    rec.lang = lang;
    rec.interimResults = false;
    rec.maxAlternatives = 1;
    state.buyerRecognition = rec;
    state.buyerManualStop = false;
    showToast(`Buyer mic listening (${lang})... Speak now`);

    rec.onresult = (event) => {
      if (state.buyerRecognition !== rec) return;
      const spoken = event.results[0][0].transcript.trim();
      if (spoken) {
        els.buyerMessageInput.value = spoken;
        sendBuyerMessage(spoken);
      }
    };

    rec.onerror = (event) => {
      if (state.buyerRecognition !== rec) return;
      const wasManual = state.buyerManualStop;
      state.buyerRecognition = null;
      if (wasManual && event.error === "aborted") return;
      handleSpeechError(event.error, "Buyer");
    };

    rec.onend = () => {
      if (state.buyerRecognition === rec) {
        state.buyerRecognition = null;
      }
    };

    try {
      rec.start();
    } catch (err) {
      state.buyerRecognition = null;
      showToast("Could not start buyer mic: " + err.message, true);
    }
  }

  async function parseVendorTranscript(transcript, lang = "auto") {
    const text = transcript.trim();
    if (!text) {
      showToast("Enter or speak a transcript first.", true);
      return;
    }

    els.parseTranscriptBtn.disabled = true;
    els.parseTranscriptBtn.textContent = "Extracting...";
    try {
      const res = await apiRequest("/api/voice/parse", {
        method: "POST",
        body: JSON.stringify({
          transcript: text,
          language: lang,
          vendor_name: state.activeProduct ? state.activeProduct.vendor_name : undefined,
          delivery_info: state.activeProduct ? state.activeProduct.delivery_info : undefined,
        }),
      });
      renderDraft(res);
      state.lastReadbackText = res.speech_readback;
      speakText(res.speech_readback, "en-IN");
    } catch (err) {
      showToast(err.message, true);
    } finally {
      els.parseTranscriptBtn.disabled = false;
      els.parseTranscriptBtn.textContent = "Extract Details";
    }
  }

  function renderDraft(parseRes) {
    const ex = parseRes.extracted;
    els.draftPanel.classList.remove("hidden");
    els.draftPrompt.textContent = parseRes.confirmation_prompt;
    els.confidenceBadge.textContent = `${Math.round(parseRes.confidence * 100)}% Confidence`;
    els.confidenceBadge.className = parseRes.is_ambiguous ? "pill pill-danger" : "pill pill-emerald";

    els.ambiguityList.replaceChildren();
    if (parseRes.is_ambiguous && parseRes.ambiguity_reasons.length > 0) {
      els.ambiguityBox.classList.remove("hidden");
      parseRes.ambiguity_reasons.forEach((reason) => {
        const li = document.createElement("li");
        li.textContent = reason;
        els.ambiguityList.appendChild(li);
      });
    } else {
      els.ambiguityBox.classList.add("hidden");
    }

    els.draftVendorName.value = ex.vendor_name || "";
    els.draftProductName.value = ex.product_name || "";
    els.draftQuantity.value = ex.quantity ?? "";
    els.draftUnit.value = ex.unit || "pcs";
    els.draftListedPrice.value = ex.listed_price ?? "";
    els.draftMinPrice.value = ex.min_price ?? "";
    els.draftAvailability.value = ex.availability || "Ready Now";
    els.draftDelivery.value = ex.delivery_info || "";
    els.draftOriginalTranscript.value = ex.original_transcript || "";
  }

  async function submitConfirmedInventory(event) {
    event.preventDefault();
    const listed = Number(els.draftListedPrice.value);
    const minimum = Number(els.draftMinPrice.value);
    const qty = Number(els.draftQuantity.value);

    if (!Number.isFinite(qty) || qty < 0) {
      showToast("Please enter a valid quantity before confirming.", true);
      return;
    }
    if (!Number.isFinite(listed) || listed <= 0) {
      showToast("Please enter a valid listed price.", true);
      return;
    }
    if (!Number.isFinite(minimum) || minimum <= 0 || minimum > listed) {
      showToast("Minimum price must be positive and not exceed listed price.", true);
      return;
    }

    els.confirmPublishBtn.disabled = true;
    try {
      const updated = await apiRequest("/api/inventory/confirm", {
        method: "POST",
        body: JSON.stringify({
          vendor_name: els.draftVendorName.value.trim(),
          product_name: els.draftProductName.value.trim(),
          quantity: Math.round(qty),
          unit: els.draftUnit.value.trim(),
          listed_price: listed,
          min_price: minimum,
          availability: els.draftAvailability.value.trim(),
          delivery_info: els.draftDelivery.value.trim(),
          original_transcript: els.draftOriginalTranscript.value.trim(),
        }),
      });
      els.draftPanel.classList.add("hidden");
      els.rescuePanel.classList.add("hidden");
      showToast(`Storefront updated: ${updated.product_name} (${updated.quantity} ${updated.unit})`);
      speakText(`Storefront updated with ${updated.quantity} ${updated.unit} of ${updated.product_name}.`);
      await refreshAll();
    } catch (err) {
      showToast(err.message, true);
    } finally {
      els.confirmPublishBtn.disabled = false;
    }
  }

  // Interactive Section B Solution Demo wired to REAL /api/voice/parse & /api/inventory/confirm
  async function runSolutionExtraction(transcript, lang = "auto") {
    if (!els.solutionTranscriptText) return;
    els.solutionTranscriptText.textContent = transcript;
    try {
      const res = await apiRequest("/api/voice/parse", {
        method: "POST",
        body: JSON.stringify({
          transcript,
          language: lang,
          vendor_name: state.activeProduct ? state.activeProduct.vendor_name : undefined,
          delivery_info: state.activeProduct ? state.activeProduct.delivery_info : undefined,
        }),
      });
      const ex = res.extracted;
      state.solutionExtracted = ex;
      els.solExtProduct.textContent = ex.product_name;
      els.solExtQty.textContent = `${ex.quantity ?? 0} ${ex.unit}`;
      els.solExtPrice.textContent = `${formatINR(ex.listed_price)}/${ex.unit}`;
      els.solExtStatus.textContent = `Min ${formatINR(ex.min_price)} • ${ex.availability}`;
      els.solMiniBadge.textContent = "Preview Extracted via Live API";
      els.solMiniTitle.textContent = `${ex.product_name} — ${ex.quantity ?? 0} ${ex.unit}`;
      els.solMiniSub.textContent = `Ready at ${formatINR(ex.listed_price)}/${ex.unit}. Click "Publish to Live Storefront" to commit.`;
    } catch (err) {
      showToast(err.message, true);
    }
  }

  async function publishSolutionToStorefront() {
    if (!state.solutionExtracted) {
      await runSolutionExtraction(els.solutionTranscriptText.textContent.trim(), "auto");
    }
    const ex = state.solutionExtracted;
    if (!ex || ex.quantity === null || ex.listed_price === null || ex.min_price === null) {
      showToast("Extraction needs valid quantity and price before publishing.", true);
      return;
    }
    els.solutionPublishBtn.disabled = true;
    try {
      const updated = await apiRequest("/api/inventory/confirm", {
        method: "POST",
        body: JSON.stringify({
          vendor_name: ex.vendor_name,
          product_name: ex.product_name,
          quantity: ex.quantity,
          unit: ex.unit,
          listed_price: ex.listed_price,
          min_price: ex.min_price,
          availability: ex.availability,
          delivery_info: ex.delivery_info,
          original_transcript: ex.original_transcript,
        }),
      });
      els.solMiniBadge.textContent = "Published to Live Storefront";
      els.solMiniTitle.textContent = `${updated.product_name} — ${updated.quantity} ${updated.unit}`;
      els.solMiniSub.textContent = `Live on storefront at ${formatINR(updated.effective_price)}/${updated.unit}! Scroll to Experience the Product to bargain or order.`;
      showToast(`Published ${updated.product_name} to live storefront!`);
      await refreshAll();
    } catch (err) {
      showToast(err.message, true);
    } finally {
      els.solutionPublishBtn.disabled = false;
    }
  }

  function renderStorefront(active, items) {
    state.activeProduct = active;
    state.catalog = items;

    els.storeVendorName.textContent = active.vendor_name;
    els.storeUpdatedAt.textContent = "Updated " + new Date(active.updated_at).toLocaleTimeString();
    els.storeProductName.textContent = active.product_name;
    els.storePrice.textContent = formatINR(active.effective_price);
    els.storeFloorHint.textContent = `Min bargain floor: ${formatINR(active.min_price)}`;
    els.storeStock.textContent = String(active.quantity);
    els.storeUnit.textContent = active.unit;
    els.storeDeliveryInfo.textContent = `Delivery: ${active.delivery_info}`;

    if (active.dead_hour_active && active.effective_price < active.listed_price) {
      els.storeOriginalPrice.textContent = formatINR(active.listed_price);
      els.storeOriginalPrice.classList.remove("hidden");
      els.clearDeadHourBtn.classList.remove("hidden");
    } else {
      els.storeOriginalPrice.classList.add("hidden");
      els.clearDeadHourBtn.classList.add("hidden");
    }

    if (active.promo_message) {
      els.storePromoBanner.textContent = active.promo_message;
      els.storePromoBanner.classList.remove("hidden");
    } else {
      els.storePromoBanner.classList.add("hidden");
    }

    els.storeAvailabilityBadge.textContent = active.availability;
    els.storeAvailabilityBadge.className =
      active.quantity === 0
        ? "pill pill-danger"
        : active.quantity <= 5
        ? "pill pill-amber"
        : "pill pill-emerald";

    els.storeQuickBuyOneBtn.disabled = active.quantity < 1;

    els.catalogList.replaceChildren();
    items.forEach((item) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = item.id === active.id ? "catalog-item active" : "catalog-item";
      btn.textContent = `${item.product_name} (${item.quantity} ${item.unit} • ${formatINR(item.effective_price)})`;
      btn.addEventListener("click", async () => {
        try {
          await apiRequest(`/api/inventory/activate/${item.id}`, { method: "POST" });
          await refreshAll();
          showToast(`Switched storefront to ${item.product_name}`);
        } catch (err) {
          showToast(err.message, true);
        }
      });
      els.catalogList.appendChild(btn);
    });
  }

  function wrapCanvasText(ctx, text, x, y, maxWidth, lineHeight) {
    const words = String(text || "").split(/\s+/);
    let line = "";
    let currentY = y;
    for (let i = 0; i < words.length; i++) {
      const testLine = line ? `${line} ${words[i]}` : words[i];
      if (ctx.measureText(testLine).width > maxWidth && line) {
        ctx.fillText(line, x, currentY);
        line = words[i];
        currentY += lineHeight;
      } else {
        line = testLine;
      }
    }
    if (line) ctx.fillText(line, x, currentY);
    return currentY;
  }

  function drawRoundedRect(ctx, x, y, w, h, r) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }

  function renderPosterCanvas(poster) {
    state.poster = poster;
    els.posterOrderUrl.textContent = poster.order_url;

    const canvas = els.posterCanvas;
    const ctx = canvas.getContext("2d");
    const W = canvas.width;
    const H = canvas.height;

    const grad = ctx.createLinearGradient(0, 0, W, H);
    grad.addColorStop(0, "#06110d");
    grad.addColorStop(1, "#0f271e");
    ctx.fillStyle = grad;
    ctx.fillRect(0, 0, W, H);

    ctx.strokeStyle = "rgba(212, 191, 255, 0.45)";
    ctx.lineWidth = 3;
    drawRoundedRect(ctx, 26, 26, W - 52, H - 52, 24);
    ctx.stroke();

    ctx.fillStyle = "rgba(212, 191, 255, 0.14)";
    drawRoundedRect(ctx, 60, 62, 460, 44, 22);
    ctx.fill();
    ctx.strokeStyle = "rgba(212, 191, 255, 0.5)";
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.fillStyle = "#d4bfff";
    ctx.font = "700 18px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    const badgeText = poster.dead_hour_active
      ? `DEAD-HOUR FLASH • ${poster.dead_hour_discount_pct}% OFF`
      : "FRESH LOCAL DROP • VOICE VERIFIED";
    ctx.fillText(badgeText, 84, 90);

    ctx.fillStyle = "#dfd8c9";
    ctx.font = "600 24px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.fillText(poster.vendor_name, 60, 162);

    ctx.fillStyle = "#f7f2e8";
    ctx.font = "800 50px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    wrapCanvasText(ctx, poster.product_name, 60, 228, 680, 58);

    ctx.fillStyle = "#0a1d16";
    drawRoundedRect(ctx, 60, 310, 680, 195, 22);
    ctx.fill();
    ctx.strokeStyle = "rgba(247, 242, 232, 0.16)";
    ctx.lineWidth = 2;
    ctx.stroke();

    ctx.fillStyle = "#a6a39a";
    ctx.font = "700 18px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.fillText("TODAY'S OFFER PRICE", 92, 358);

    ctx.fillStyle = "#f5b942";
    ctx.font = "800 76px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.fillText(formatINR(poster.effective_price), 92, 436);

    ctx.fillStyle = "#dfd8c9";
    ctx.font = "600 21px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    const priceSub =
      poster.dead_hour_active && poster.effective_price < poster.listed_price
        ? `Was ${formatINR(poster.listed_price)} per ${poster.unit}`
        : `Per ${poster.unit}`;
    ctx.fillText(priceSub, 92, 476);

    ctx.fillStyle = poster.quantity > 0 ? "rgba(45, 212, 122, 0.14)" : "rgba(248, 113, 113, 0.14)";
    drawRoundedRect(ctx, 470, 344, 240, 124, 18);
    ctx.fill();
    ctx.strokeStyle = poster.quantity > 0 ? "rgba(45, 212, 122, 0.45)" : "rgba(248, 113, 113, 0.45)";
    ctx.stroke();

    ctx.fillStyle = poster.quantity > 0 ? "#2dd47a" : "#fecaca";
    ctx.font = "700 18px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.fillText(poster.availability, 494, 386);

    ctx.fillStyle = "#f7f2e8";
    ctx.font = "800 34px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.fillText(`${poster.quantity} ${poster.unit}`, 494, 434);

    ctx.fillStyle = "#ffd06b";
    ctx.font = "600 24px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    wrapCanvasText(ctx, poster.promo_message, 60, 560, 680, 32);

    ctx.fillStyle = "#dfd8c9";
    ctx.font = "500 21px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    wrapCanvasText(ctx, `Delivery: ${poster.delivery_info}`, 60, 622, 680, 28);

    ctx.fillStyle = "#f7f2e8";
    drawRoundedRect(ctx, 60, 674, 680, 232, 20);
    ctx.fill();

    ctx.fillStyle = "#081510";
    ctx.font = "800 28px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.fillText("Scan to Order Live", 312, 744);
    ctx.fillStyle = "#33413b";
    ctx.font = "500 20px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.fillText("Chat or bargain directly with our", 312, 784);
    ctx.fillText("KuralConnect AI Sales Assistant", 312, 814);
    ctx.fillStyle = "#9a5d07";
    ctx.font = "600 16px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    wrapCanvasText(ctx, poster.order_url, 312, 858, 405, 22);

    ctx.fillStyle = "#a6a39a";
    ctx.font = "600 17px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.fillText("KuralConnect • Turning Every Vendor's Voice into Local Customers", 60, 946);

    const qrImg = new Image();
    qrImg.onload = () => {
      ctx.drawImage(qrImg, 84, 692, 196, 196);
    };
    qrImg.src = poster.qr_svg_data_uri;
  }

  function downloadPosterPng() {
    const canvas = els.posterCanvas;
    canvas.toBlob((blob) => {
      if (!blob) {
        showToast("Unable to export PNG.", true);
        return;
      }
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      const slug = (state.activeProduct?.product_name || "kuralconnect-poster")
        .toLowerCase()
        .replace(/[^a-z0-9]+/g, "-");
      link.href = url;
      link.download = `${slug}-poster.png`;
      document.body.appendChild(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      showToast("Promotional poster PNG downloaded!");
    }, "image/png");
  }

  function appendChatBubble(senderLabel, text, role) {
    const bubble = document.createElement("div");
    bubble.className = `chat-bubble ${role}`;
    const meta = document.createElement("span");
    meta.className = "chat-meta";
    meta.textContent = senderLabel;
    const body = document.createElement("span");
    body.textContent = text;
    bubble.appendChild(meta);
    bubble.appendChild(body);
    els.chatFeed.appendChild(bubble);
    els.chatFeed.scrollTop = els.chatFeed.scrollHeight;
  }

  async function sendBuyerMessage(rawText) {
    const msg = rawText.trim();
    if (!msg || state.pendingChatRequest) return;

    state.pendingChatRequest = true;
    els.sendBuyerMsgBtn.disabled = true;
    const buyerName = els.buyerNameInput.value.trim() || "Local Customer";
    appendChatBubble(buyerName, msg, "buyer");
    els.buyerMessageInput.value = "";

    const idemKey = "chat-" + Date.now() + "-" + Math.random().toString(36).slice(2, 8);
    try {
      const res = await apiRequest("/api/assistant/message", {
        method: "POST",
        body: JSON.stringify({
          message: msg,
          session_id: state.sessionId,
          buyer_name: buyerName,
          product_id: state.activeProduct ? state.activeProduct.id : null,
          idempotency_key: idemKey,
        }),
      });
      appendChatBubble("KuralConnect Assistant", res.reply, "assistant");
      speakText(res.speech_text);

      if (res.order_created) {
        playOrderChime();
        showToast(`Order ${res.order_created.order_id} confirmed!`);
        await refreshAll();
      } else if (res.inventory) {
        renderStorefront(res.inventory, state.catalog);
      }
    } catch (err) {
      appendChatBubble("System", err.message, "assistant");
      showToast(err.message, true);
    } finally {
      state.pendingChatRequest = false;
      els.sendBuyerMsgBtn.disabled = false;
    }
  }

  async function quickBookOne() {
    if (!state.activeProduct || state.pendingOrderRequest) return;
    state.pendingOrderRequest = true;
    els.storeQuickBuyOneBtn.disabled = true;
    const buyerName = els.buyerNameInput.value.trim() || "Walk-in Customer";
    const idemKey = "quick-" + Date.now() + "-" + Math.random().toString(36).slice(2, 8);

    try {
      const res = await apiRequest("/api/orders", {
        method: "POST",
        body: JSON.stringify({
          product_id: state.activeProduct.id,
          buyer_name: buyerName,
          quantity: 1,
          unit_price: state.activeProduct.effective_price,
          fulfillment_mode: "pickup",
          idempotency_key: idemKey,
        }),
      });
      playOrderChime();
      showToast(`Quick order ${res.order.order_id} confirmed!`);
      appendChatBubble(
        "KuralConnect Assistant",
        `Quick order ${res.order.order_id} confirmed for 1 ${res.order.unit} at ${formatINR(res.order.unit_price)}.`,
        "assistant"
      );
      await refreshAll();
    } catch (err) {
      showToast(err.message, true);
    } finally {
      state.pendingOrderRequest = false;
      els.storeQuickBuyOneBtn.disabled = false;
    }
  }

  function renderOrders(orders) {
    state.orders = orders;
    els.orderCountBadge.textContent = `${orders.length} Order${orders.length === 1 ? "" : "s"}`;
    els.ordersList.replaceChildren();

    if (orders.length === 0) {
      const empty = document.createElement("div");
      empty.className = "empty-state";
      empty.textContent = "No orders confirmed yet. Ask the AI Buyer Assistant to confirm an order!";
      els.ordersList.appendChild(empty);
      return;
    }

    orders.forEach((order) => {
      const card = document.createElement("div");
      card.className = "order-card";

      const info = document.createElement("div");
      info.className = "order-info";

      const title = document.createElement("h4");
      title.textContent = `${order.order_id} • ${order.product_name} (${order.quantity} ${order.unit})`;

      const line1 = document.createElement("p");
      line1.textContent = `Buyer: ${order.buyer_name} • ${formatINR(order.unit_price)} × ${order.quantity} = ${formatINR(order.total_amount)}`;

      const line2 = document.createElement("p");
      line2.textContent = `Ref: ${order.demo_upi_reference} • ${order.status}`;

      info.appendChild(title);
      info.appendChild(line1);
      info.appendChild(line2);

      const qrBox = document.createElement("div");
      qrBox.className = "order-qr";
      if (order.demo_qr_svg_data_uri) {
        const img = document.createElement("img");
        img.src = order.demo_qr_svg_data_uri;
        img.alt = `Demo payment QR for ${order.order_id}`;
        qrBox.appendChild(img);
      }
      const badge = document.createElement("span");
      badge.textContent = "DEMO UPI QR";
      qrBox.appendChild(badge);

      card.appendChild(info);
      card.appendChild(qrBox);
      els.ordersList.appendChild(card);
    });
  }

  async function triggerDeadHourAnalysis() {
    els.triggerDeadHourBtn.disabled = true;
    try {
      const productId = state.activeProduct ? `?product_id=${state.activeProduct.id}` : "";
      const plan = await apiRequest(`/api/dead-hour/analyze${productId}`, { method: "POST" });
      state.rescuePlan = plan;
      els.rescuePanel.classList.remove("hidden");
      els.rescueIdleText.textContent = `${plan.simulated_idle_minutes} mins`;
      els.rescueOrdersLastHour.textContent = `${plan.simulated_orders_last_hour} orders in last hour`;
      els.rescueDiscountPct.textContent = `${plan.suggested_discount_pct}% OFF`;
      els.rescuePriceImpact.textContent = `${formatINR(plan.current_price)} → ${formatINR(plan.proposed_price)}`;
      els.rescueMarginBuffer.textContent = formatINR(plan.margin_above_min);
      els.rescueExplanation.textContent = plan.impact_explanation;
      els.rescueCampaignText.textContent = plan.simulated_campaign_preview;
      els.approveRescueBtn.disabled = !plan.can_discount;
    } catch (err) {
      showToast(err.message, true);
    } finally {
      els.triggerDeadHourBtn.disabled = false;
    }
  }

  async function approveDeadHourOffer() {
    if (!state.rescuePlan || !state.rescuePlan.can_discount) return;
    els.approveRescueBtn.disabled = true;
    try {
      await apiRequest("/api/dead-hour/apply", {
        method: "POST",
        body: JSON.stringify({
          product_id: state.rescuePlan.product_id,
          discount_pct: state.rescuePlan.suggested_discount_pct,
          approved: true,
        }),
      });
      els.rescuePanel.classList.add("hidden");
      showToast(`Dead-Hour ${state.rescuePlan.suggested_discount_pct}% flash offer applied!`);
      speakText(`Dead-Hour Rescue activated! Price updated to ${state.rescuePlan.proposed_price} rupees.`);
      await refreshAll();
    } catch (err) {
      showToast(err.message, true);
    } finally {
      els.approveRescueBtn.disabled = false;
    }
  }

  async function clearDeadHourOffer() {
    if (!state.activeProduct) return;
    try {
      await apiRequest(`/api/dead-hour/clear?product_id=${state.activeProduct.id}`, { method: "POST" });
      showToast("Restored original listed price.");
      await refreshAll();
    } catch (err) {
      showToast(err.message, true);
    }
  }

  async function refreshAll() {
    const [invData, posterData, ordersData] = await Promise.all([
      apiRequest("/api/inventory"),
      apiRequest("/api/poster"),
      apiRequest("/api/orders"),
    ]);
    renderStorefront(invData.active, invData.items);
    renderPosterCanvas(posterData);
    renderOrders(ordersData);
  }

  function wireEvents() {
    els.ttsToggleBtn.addEventListener("click", () => {
      state.ttsEnabled = !state.ttsEnabled;
      els.ttsToggleBtn.setAttribute("aria-pressed", String(state.ttsEnabled));
      els.ttsToggleBtn.textContent = `Voice Readback: ${state.ttsEnabled ? "ON" : "OFF"}`;
      if (!state.ttsEnabled && "speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
    });

    els.speakTamilBtn.addEventListener("click", () => startVendorVoice("ta-IN"));
    if (els.speakHindiBtn) {
      els.speakHindiBtn.addEventListener("click", () => startVendorVoice("hi-IN"));
    }
    els.speakEnBtn.addEventListener("click", () => startVendorVoice("en-IN"));
    els.stopMicBtn.addEventListener("click", () => {
      if (state.recognition) {
        state.recognitionManualStop = true;
        try { state.recognition.stop(); } catch (_) {}
      }
      setListeningState(false, "Mic Ready");
    });

    document.querySelectorAll("[data-sample]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const sample = btn.getAttribute("data-sample") || "";
        els.vendorTranscriptInput.value = sample;
        parseVendorTranscript(sample, "auto");
      });
    });

    document.querySelectorAll(".lang-try-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const sample = btn.getAttribute("data-sample") || "";
        document.getElementById("vendor-voice").scrollIntoView({ behavior: "smooth" });
        els.vendorTranscriptInput.value = sample;
        parseVendorTranscript(sample, "auto");
      });
    });

    document.querySelectorAll(".solution-preset-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".solution-preset-btn").forEach((b) => b.classList.remove("is-active"));
        btn.classList.add("is-active");
        const txt = btn.getAttribute("data-sol-text") || "";
        const lang = btn.getAttribute("data-sol-lang") || "auto";
        runSolutionExtraction(txt, lang);
      });
    });

    if (els.solutionRunExtractBtn) {
      els.solutionRunExtractBtn.addEventListener("click", () => {
        runSolutionExtraction(els.solutionTranscriptText.textContent.trim(), "auto");
      });
    }
    if (els.solutionPublishBtn) {
      els.solutionPublishBtn.addEventListener("click", publishSolutionToStorefront);
    }

    els.parseTranscriptBtn.addEventListener("click", () => {
      parseVendorTranscript(els.vendorTranscriptInput.value, "auto");
    });

    els.readbackBtn.addEventListener("click", () => {
      speakText(state.lastReadbackText || els.draftPrompt.textContent);
    });

    els.confirmInventoryForm.addEventListener("submit", submitConfirmedInventory);
    els.rejectDraftBtn.addEventListener("click", () => {
      els.draftPanel.classList.add("hidden");
      showToast("Draft discarded. Live storefront unchanged.");
    });

    els.storeOrderNowBtn.addEventListener("click", () => {
      document.getElementById("buyer-assistant").scrollIntoView({ behavior: "smooth" });
      els.buyerMessageInput.focus();
    });
    els.storeQuickBuyOneBtn.addEventListener("click", quickBookOne);

    els.downloadPosterBtn.addEventListener("click", downloadPosterPng);

    els.buyerMicEnBtn.addEventListener("click", () => startBuyerVoice("en-IN"));
    els.buyerMicTaBtn.addEventListener("click", () => startBuyerVoice("ta-IN"));

    document.querySelectorAll(".buyer-chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        const msg = btn.getAttribute("data-msg") || "";
        sendBuyerMessage(msg);
      });
    });

    els.buyerChatForm.addEventListener("submit", (e) => {
      e.preventDefault();
      sendBuyerMessage(els.buyerMessageInput.value);
    });

    els.triggerDeadHourBtn.addEventListener("click", triggerDeadHourAnalysis);
    els.approveRescueBtn.addEventListener("click", approveDeadHourOffer);
    els.dismissRescueBtn.addEventListener("click", () => els.rescuePanel.classList.add("hidden"));
    els.clearDeadHourBtn.addEventListener("click", clearDeadHourOffer);
  }

  async function init() {
    if (window.KuralCharacters) window.KuralCharacters.init();
    if (window.KuralAnimations) window.KuralAnimations.init();
    checkSpeechSupport();
    wireEvents();
    appendChatBubble(
      "KuralConnect Assistant",
      "Vanakkam! Ask me about stock, price, or bargain respectfully — or say 'Okay, confirm 2' to book your order.",
      "assistant"
    );
    try {
      await refreshAll();
      await runSolutionExtraction("இன்று பத்து கிலோ தக்காளி வந்திருக்கு. கிலோ நாற்பது ரூபாய்.", "ta-IN");
    } catch (err) {
      showToast("Failed to load storefront: " + err.message, true);
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();

(() => {
  "use strict";

  const CHARACTERS = [
    {
      id: "muthuvel",
      name: "Muthuvel",
      role: "Vegetable Vendor",
      location: "Koyambedu & Local Lanes",
      business: "Fresh daily vegetables from a woven bamboo basket",
      problem: "Hands are full sorting tomatoes and brinjals during the 7 AM rush — typing SKU updates on a phone is impossible.",
      solution: "Speaks once in Tamil ('10 kg tomato ₹40') and KuralConnect updates his live stock and price instantly.",
      quote: "இன்று பத்து கிலோ தக்காளி வந்திருக்கு.",
      image: "/static/assets/characters/vegetable-vendor.svg",
      accent: "emerald",
      layoutSpan: "wide",
      paradeScale: 1.04,
      paradeOffset: 6,
    },
    {
      id: "meenakshi",
      name: "Meenakshi",
      role: "Flower Seller",
      location: "Mylapore Temple Street",
      business: "Fresh jasmine (malligai) & marigold garlands",
      problem: "Perishable flowers wilt by evening; manual WhatsApp replies delay urgent festival and pooja orders.",
      solution: "Updates muzham counts by voice and uses Dead-Hour Rescue to clear remaining garlands before nightfall.",
      quote: "Fresh malligai poo 20 muzham ready!",
      image: "/static/assets/characters/flower-seller.svg",
      accent: "lilac",
      layoutSpan: "tall",
      paradeScale: 1.0,
      paradeOffset: -6,
    },
    {
      id: "selvam",
      name: "Selvam",
      role: "Tea-Stall Owner",
      location: "T. Nagar Corner",
      business: "Filter coffee, ginger chai & evening sundal snacks",
      problem: "No time to check messages while pouring boiling chai for commuters during peak breaks.",
      solution: "KuralConnect's AI Assistant answers stock and price questions automatically and chimes on confirmed orders.",
      quote: "Hot masala sundal 25 packet ready!",
      image: "/static/assets/characters/tea-stall-owner.svg",
      accent: "amber",
      layoutSpan: "standard",
      paradeScale: 1.02,
      paradeOffset: 2,
    },
    {
      id: "kaveri",
      name: "Kaveri",
      role: "Fruit Seller",
      location: "Neighbourhood Pushcart",
      business: "Seasonal mangoes, pomegranates & bananas",
      problem: "Customers constantly ask for discounts; tracking what price floor she can accept gets chaotic.",
      solution: "Sets a confidential minimum price by voice so the AI Assistant negotiates politely without undercutting her.",
      quote: "Sweet mangoes ready, ₹120/kg, min ₹105.",
      image: "/static/assets/characters/fruit-seller.svg",
      accent: "amber",
      layoutSpan: "standard",
      paradeScale: 1.05,
      paradeOffset: -10,
    },
    {
      id: "raghavan",
      name: "Raghavan",
      role: "Kirana Shop Owner",
      location: "Madurai Street Store",
      business: "Homemade snacks, ghee murukku & pantry staples",
      problem: "Handwritten paper ledgers leave neighbourhood families guessing whether items are still in stock.",
      solution: "Generates a live storefront and scannable QR poster that stays synchronized with every confirmed order.",
      quote: "30 box ghee murukku ready, ₹150.",
      image: "/static/assets/characters/kirana-owner.svg",
      accent: "emerald",
      layoutSpan: "wide",
      paradeScale: 1.03,
      paradeOffset: 4,
    },
    {
      id: "ananya",
      name: "Ananya",
      role: "Local Customer",
      location: "College & Home Buyer",
      business: "Orders fresh snacks & flowers from nearby trusted sellers",
      problem: "Wants to know real availability and fair local prices before walking to the market.",
      solution: "Scans the vendor's poster QR or chats with the AI Assistant to bargain fairly and reserve stock in seconds.",
      quote: "Can you give 2 boxes for ₹135?",
      image: "/static/assets/characters/young-customer.svg",
      accent: "lilac",
      layoutSpan: "standard",
      paradeScale: 0.98,
      paradeOffset: 10,
    },
    {
      id: "arjun",
      name: "Arjun",
      role: "Delivery Partner",
      location: "3 km Hyperlocal Radius",
      business: "Neighborhood pickup & doorstep handoff",
      problem: "Unclear handwritten order slips cause confusion between pickup and local doorstep deliveries.",
      solution: "Receives clear, deduplicated order IDs with exact item counts, customer names, and fulfillment modes.",
      quote: "Order KC-2026 confirmed for delivery!",
      image: "/static/assets/characters/delivery-partner.svg",
      accent: "emerald",
      layoutSpan: "standard",
      paradeScale: 1.04,
      paradeOffset: -4,
    },
    {
      id: "sundari",
      name: "Paati Sundari",
      role: "Elderly Local Customer",
      location: "West Mambalam",
      business: "Daily household shopper valuing voice accessibility",
      problem: "Small keyboard buttons and English-only checkout apps make ordering groceries tiring and inaccessible.",
      solution: "Speaks in comfortable Tamil to check availability and hears clear voice confirmations read back aloud.",
      quote: "மல்லிகை பூ இருக்கா? 2 முழம் வேண்டும்.",
      image: "/static/assets/characters/elderly-customer.svg",
      accent: "lilac",
      layoutSpan: "tall",
      paradeScale: 0.97,
      paradeOffset: 8,
    },
  ];

  const PROBLEM_CARDS = [
    {
      tag: "01 • Memory Load",
      title: "Remembering stock across rush hours",
      description: "Tracking how many boxes, plates, or muzhams remain while serving walk-in buyers leads to accidental overselling.",
      character: CHARACTERS[0],
    },
    {
      tag: "02 • Price Floors",
      title: "Managing listed rates and minimum bargains",
      description: "Every vendor knows their lowest acceptable rate, yet busy helpers or messy chats risk selling below margin.",
      character: CHARACTERS[3],
    },
    {
      tag: "03 • Order Chaos",
      title: "Tracking customer orders without spreadsheets",
      description: "Verbal promises and scattered messages create missed bookings, duplicate entries, and frustrated regular buyers.",
      character: CHARACTERS[4],
    },
    {
      tag: "04 • Language Friction",
      title: "Communicating naturally in local languages",
      description: "English-only merchant forms exclude fluent Tamil and Hindi business owners as well as elderly neighbourhood shoppers.",
      character: CHARACTERS[7],
    },
    {
      tag: "05 • Slow Windows",
      title: "Updating products before perishables spoil",
      description: "Afternoon lulls leave fresh flowers and snacks unsold because launching a quick local discount takes too much effort.",
      character: CHARACTERS[1],
    },
    {
      tag: "06 • Peak-Hour Stress",
      title: "Serving counter queues & online enquiries together",
      description: "A tea master pouring boiling chai cannot stop to type replies to every 'Is it available?' message.",
      character: CHARACTERS[2],
    },
  ];

  function createEl(tag, className, text) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (text !== undefined) el.textContent = text;
    return el;
  }

  function renderCharacterParade() {
    const track = document.getElementById("characterParadeTrack");
    const spotImg = document.getElementById("spotlightImg");
    const spotRole = document.getElementById("spotlightRole");
    const spotName = document.getElementById("spotlightName");
    const spotBusiness = document.getElementById("spotlightBusiness");
    const spotProblem = document.getElementById("spotlightProblem");
    const spotSolution = document.getElementById("spotlightSolution");
    const spotQuote = document.getElementById("spotlightQuote");
    if (!track || !spotName) return;

    function selectCharacter(charObj, activeBtn) {
      track.querySelectorAll(".parade-card").forEach((btn) => {
        btn.classList.remove("is-selected");
        btn.setAttribute("aria-pressed", "false");
      });
      if (activeBtn) {
        activeBtn.classList.add("is-selected");
        activeBtn.setAttribute("aria-pressed", "true");
      }
      spotImg.src = charObj.image;
      spotImg.alt = `${charObj.name} — ${charObj.role}`;
      spotRole.textContent = `${charObj.role} • ${charObj.location}`;
      spotName.textContent = charObj.name;
      spotBusiness.textContent = charObj.business;
      spotProblem.textContent = charObj.problem;
      spotSolution.textContent = charObj.solution;
      spotQuote.textContent = `“${charObj.quote}”`;
    }

    track.replaceChildren();
    CHARACTERS.forEach((charObj, index) => {
      const btn = createEl("button", "parade-card reveal");
      btn.type = "button";
      btn.dataset.characterId = charObj.id;
      btn.setAttribute("aria-pressed", index === 0 ? "true" : "false");
      btn.style.setProperty("--parade-offset", `${charObj.paradeOffset}px`);
      btn.style.setProperty("--parade-scale", String(charObj.paradeScale));
      btn.style.setProperty("--stagger", `${index * 45}ms`);

      const portraitWrap = createEl("span", "parade-portrait-wrap");
      const img = createEl("img", "parade-avatar");
      img.src = charObj.image;
      img.alt = `${charObj.name} (${charObj.role})`;
      img.loading = "eager";
      portraitWrap.appendChild(img);

      const meta = createEl("span", "parade-meta");
      const nameSpan = createEl("strong", "parade-name", charObj.name);
      const roleSpan = createEl("small", "parade-role", charObj.role);
      meta.append(nameSpan, roleSpan);

      btn.append(portraitWrap, meta);
      btn.addEventListener("mouseenter", () => selectCharacter(charObj, btn));
      btn.addEventListener("focus", () => selectCharacter(charObj, btn));
      btn.addEventListener("click", () => selectCharacter(charObj, btn));

      track.appendChild(btn);
      if (index === 0) selectCharacter(charObj, btn);
    });
  }

  function renderProblemStoryCards() {
    const container = document.getElementById("problemCardsTrack");
    if (!container) return;
    container.replaceChildren();

    PROBLEM_CARDS.forEach((item, idx) => {
      const card = createEl("article", "problem-card reveal");
      card.style.setProperty("--stagger", `${idx * 55}ms`);

      const top = createEl("div", "problem-card-top");
      const tag = createEl("span", "editorial-tag editorial-tag-ink", item.tag);
      const img = createEl("img", "problem-thumb");
      img.src = item.character.image;
      img.alt = `${item.character.name} — ${item.character.role}`;
      top.append(tag, img);

      const title = createEl("h3", "problem-title", item.title);
      const desc = createEl("p", "problem-desc", item.description);
      const who = createEl("span", "problem-who", `${item.character.name} • ${item.character.role}`);

      card.append(top, title, desc, who);
      container.appendChild(card);
    });
  }

  function renderVendorGallery() {
    const grid = document.getElementById("vendorGalleryGrid");
    if (!grid) return;
    grid.replaceChildren();

    CHARACTERS.forEach((charObj, idx) => {
      const card = createEl("article", `gallery-card span-${charObj.layoutSpan} accent-${charObj.accent} reveal`);
      card.tabIndex = 0;
      card.style.setProperty("--stagger", `${idx * 45}ms`);

      const artWrap = createEl("div", "gallery-art");
      const img = createEl("img");
      img.src = charObj.image;
      img.alt = `${charObj.name} — ${charObj.role}`;
      const bubble = createEl("span", "gallery-quote", `“${charObj.quote}”`);
      artWrap.append(img, bubble);

      const body = createEl("div", "gallery-body");
      const kicker = createEl("span", "editorial-tag editorial-tag-ink", `${charObj.role} • ${charObj.location}`);
      const name = createEl("h3", "gallery-name", charObj.name);
      const story = createEl("p", "gallery-story", charObj.business);

      const details = createEl("div", "gallery-details");
      const chal = createEl("p");
      const chalLbl = createEl("strong", null, "Challenge: ");
      chal.append(chalLbl, document.createTextNode(charObj.problem));

      const sol = createEl("p");
      const solLbl = createEl("strong", null, "KuralConnect: ");
      sol.append(solLbl, document.createTextNode(charObj.solution));

      details.append(chal, sol);
      body.append(kicker, name, story, details);
      card.append(artWrap, body);

      card.addEventListener("click", () => {
        grid.querySelectorAll(".gallery-card").forEach((c) => c.classList.remove("is-focused"));
        card.classList.add("is-focused");
      });

      grid.appendChild(card);
    });
  }

  window.KuralCharacters = {
    CHARACTERS,
    init() {
      renderCharacterParade();
      renderProblemStoryCards();
      renderVendorGallery();
    },
  };
})();

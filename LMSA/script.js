/*
  RouteCraft prototype shell
  This file manages screen navigation, level metadata, and placeholder interactions.
*/

const GAME_NAME = "RouteCraft";
const STAR_FULL = String.fromCharCode(9733);
const STAR_EMPTY = String.fromCharCode(9734);
const CONSOLE_REF_HIDDEN_ATTRIBUTE = "consoleRefHidden";
const GAME_CONSOLE_REF_SELECTORS = [
  "#game .top-bar",
  "#game .top-bar > .stat-pill",
  "#game .control-panel",
  "#game .control-panel .panel-section",
  "#game .control-panel .section-heading",
  "#game .control-panel .control-list",
  "#game .control-panel .control-list > *",
  "#game .map-panel",
  "#game .map-panel__header > div",
  "#game .shop-panel",
  "#game .shop-panel .panel-section",
  "#game .shop-panel .section-heading",
  "#game .shop-list",
  "#game .shop-card",
  "#game .shop-card__visual",
  "#game .shop-card__title",
  "#game .shop-card > button",
  "#game .button-column",
  "#game .button-column > *",
].join(", ");

const LEVELS = [
  {
    name: "Level 1 - Foundry Morning",
    difficulty: "Easy",
    benchmark: "$4,800",
    demand: "42 riders",
    routeLimit: "60 min",
    dutyLimit: "4.0 hrs",
    intersections: "7 intersections",
    edgePickups: "9 road pickups",
    progressStars: 2,
    description: "A compact teaching map built around short corridors and visible clustered demand near the plant",
    featuredRules: [
      "Employees wait along roads, not at intersections",
      "Every route must start and end at LMSA",
      "Cheaper complete plans score better than bloated ones",
    ],
    gameDescription:
      "Plan one bus at a time, preview route consequences before dispatch, and clear edge demand without buying more fleet than the network actually needs",
    pressureLabel: "Employees On Roads",
    mapTitle: "Foundry District Network",
    mapBadge: "Employees Live On Edges",
    planningInfo:
      "Demand is attached to road segments, so the main choice is how to traverse the graph efficiently, not which stop to click first",
    objectives: [
      "Serve all remaining employee demand and bring every rider back to LMSA",
      "Stay within route time, duty time, and bus capacity constraints",
      "Beat the benchmark with fewer wasted miles and fewer unnecessary buses",
    ],
    stats: {
      selectedBus: "Coach H01",
      routeTime: "38 / 60 min",
      dutyTime: "2.1 / 4.0 hrs",
      load: "14 / 20",
      totalCost: "$3,920 / $4,800",
      remainingDemand: "18 riders",
    },
    results: {
      subtitle: "Cost, benchmark, and star summary",
      playerCost: "$4,850",
      optimalCost: "$4,420",
      gap: "9.7%",
      budget: "$4,800",
      fleet: "2 buses",
      starsEarned: 2,
      summary:
        "You cleared all demand and stayed fairly close to the benchmark, but one extra purchase kept the solution from matching the cheapest known plan",
      highlights: [
        "All riders delivered back to LMSA",
        "4 routes dispatched across 2 buses",
        "Cost mostly driven by one additional cleanup trip",
      ],
    },
  },
  {
    name: "Level 2 - Swing Shift",
    difficulty: "Easy",
    benchmark: "$5,200",
    demand: "51 riders",
    routeLimit: "55 min",
    dutyLimit: "4.0 hrs",
    intersections: "8 intersections",
    edgePickups: "11 road pickups",
    progressStars: 3,
    description: "A tighter route clock forces you to split demand cleanly instead of chasing long all-in-one loops",
    featuredRules: [
      "Short route windows punish overextended loops",
      "A cheap cleanup bus can beat a second full-size bus",
      "The benchmark rewards clean batching over brute force",
    ],
    gameDescription:
      "This level introduces a stricter route limit, so the winning move is often a clean second trip instead of one oversized route",
    pressureLabel: "Tighter Route Window",
    mapTitle: "Swing Shift Corridor",
    mapBadge: "55 Minute Route Cap",
    planningInfo:
      "The network is still compact, but the route timer now matters more than raw distance so avoid routes that look efficient but overrun the cap",
    objectives: [
      "Cover staggered demand without breaking the 55-minute route limit",
      "Keep reuse efficient so duty time still supports a second trip",
      "Stay near the $5,200 benchmark with minimal cleanup mileage",
    ],
    stats: {
      selectedBus: "Shuttle M02",
      routeTime: "41 / 55 min",
      dutyTime: "2.7 / 4.0 hrs",
      load: "5 / 6",
      totalCost: "$4,260 / $5,200",
      remainingDemand: "22 riders",
    },
    results: {
      subtitle: "Benchmark check for the swing shift pickup wave",
      playerCost: "$5,290",
      optimalCost: "$4,980",
      gap: "6.2%",
      budget: "$5,200",
      fleet: "2 buses",
      starsEarned: 2,
      summary:
        "Your plan stayed compact and legal, but one route was a little too fragmented and left a small efficiency gap against the benchmark",
      highlights: [
        "5 routes completed with no route-limit violations",
        "A reused shuttle handled the final cleanup demand",
        "The optimal plan packs one corridor more aggressively",
      ],
    },
  },
  {
    name: "Level 3 - North Corridor",
    difficulty: "Medium",
    benchmark: "$6,100",
    demand: "58 riders",
    routeLimit: "65 min",
    dutyLimit: "4.2 hrs",
    intersections: "9 intersections",
    edgePickups: "12 road pickups",
    progressStars: 1,
    description: "Longer roads and separated demand clusters make bus reuse more valuable than simple shortest paths",
    featuredRules: [
      "Long corridors punish empty return travel",
      "Duty time starts to matter across multiple trips",
      "Large buses help, but only if you keep them full",
    ],
    gameDescription:
      "North Corridor expands the graph and asks you to think about loaded miles versus deadheading back toward LMSA",
    pressureLabel: "Long Corridor Demand",
    mapTitle: "North Corridor Network",
    mapBadge: "Duty Time Matters",
    planningInfo:
      "This is the first scenario where duty time is a real strategic resource because long routes can be feasible but still reduce how much reuse you get later",
    objectives: [
      "Serve separated road demand with minimal empty backtracking",
      "Protect duty time so your best bus can still run a second route",
      "Reach the $6,100 benchmark with a disciplined fleet mix",
    ],
    stats: {
      selectedBus: "Coach H01",
      routeTime: "49 / 65 min",
      dutyTime: "3.4 / 4.0 hrs",
      load: "17 / 20",
      totalCost: "$5,640 / $6,100",
      remainingDemand: "19 riders",
    },
    results: {
      subtitle: "Long-corridor fleet performance",
      playerCost: "$6,420",
      optimalCost: "$5,880",
      gap: "9.2%",
      budget: "$6,100",
      fleet: "3 buses",
      starsEarned: 2,
      summary:
        "You solved the corridor cleanly, but the heavy coach spent too many minutes deadheading and pushed both duty cost and fleet size upward",
      highlights: [
        "All 58 riders served across a stretched network",
        "One long route consumed most of the coach's duty window",
        "The benchmark saves cost by keeping one mid-size bus busier",
      ],
    },
  },
  {
    name: "Level 4 - Harbor Loop",
    difficulty: "Medium",
    benchmark: "$6,550",
    demand: "64 riders",
    routeLimit: "62 min",
    dutyLimit: "4.1 hrs",
    intersections: "10 intersections",
    edgePickups: "13 road pickups",
    progressStars: 2,
    description: "A looped industrial district rewards structured circulation and punishes unnecessary reversals across the bridge",
    featuredRules: [
      "Loops are strong when they keep the bus loaded",
      "Avoid wasting time crossing the same bridge twice",
      "Route shape matters as much as fleet size here",
    ],
    gameDescription:
      "Harbor Loop is about structural planning because once you commit to one side of the graph, the strong move is to finish that work before returning to LMSA",
    pressureLabel: "Bridge Crossing Pressure",
    mapTitle: "Harbor Loop District",
    mapBadge: "Loop Structure Rewards",
    planningInfo:
      "The network encourages circulation instead of short reversals so strong solutions sweep one side of the map cleanly, then unload and reset",
    objectives: [
      "Use loop structure to reduce wasted bridge travel",
      "Keep routes legal while avoiding fragmented pickups",
      "Stay close to the benchmark with clean district coverage",
    ],
    stats: {
      selectedBus: "Shuttle M02",
      routeTime: "44 / 62 min",
      dutyTime: "2.9 / 4.0 hrs",
      load: "6 / 6",
      totalCost: "$5,980 / $6,550",
      remainingDemand: "21 riders",
    },
    results: {
      subtitle: "Harbor district benchmark review",
      playerCost: "$6,690",
      optimalCost: "$6,210",
      gap: "7.7%",
      budget: "$6,550",
      fleet: "2 buses",
      starsEarned: 2,
      summary:
        "The plan was structurally strong, but one partial bridge loop left useful capacity unused and created a preventable extra leg",
      highlights: [
        "Looped routes stayed inside all hard constraints",
        "The fleet size was reasonable for this district",
        "Unused capacity on one return leg created the main gap",
      ],
    },
  },
  {
    name: "Level 5 - Storm Delay",
    difficulty: "Hard",
    benchmark: "$7,300",
    demand: "69 riders",
    routeLimit: "58 min",
    dutyLimit: "3.9 hrs",
    intersections: "10 intersections",
    edgePickups: "14 road pickups",
    progressStars: 1,
    description: "Compressed time limits and wider demand spacing force hard choices between adding fleet and overworking key buses",
    featuredRules: [
      "Short duty windows reduce how often a bus can be reused",
      "Large buses help with batching, but they are expensive mistakes",
      "Cleanup routes become much more expensive in this level",
    ],
    gameDescription:
      "Storm Delay squeezes both route and duty windows, so every extra leg and every redundant purchase is amplified in the cost function",
    pressureLabel: "Compressed Duty Window",
    mapTitle: "Storm Delay Response Map",
    mapBadge: "Tight Route + Duty Caps",
    planningInfo:
      "The hard part here is not finding a feasible plan, it is finding one that does not spiral into expensive cleanup work late in the level",
    objectives: [
      "Respect the shortened route and duty limits",
      "Avoid panic purchases by batching demand intelligently",
      "Finish near the $7,300 benchmark under compressed timing",
    ],
    stats: {
      selectedBus: "Coach H02",
      routeTime: "46 / 58 min",
      dutyTime: "3.1 / 4.0 hrs",
      load: "18 / 20",
      totalCost: "$6,840 / $7,300",
      remainingDemand: "23 riders",
    },
    results: {
      subtitle: "High-pressure scenario benchmark review",
      playerCost: "$7,610",
      optimalCost: "$7,040",
      gap: "8.1%",
      budget: "$7,300",
      fleet: "3 buses",
      starsEarned: 2,
      summary:
        "You handled the hard timing constraints well, but two short cleanup routes increased duty cost enough to miss the best-known solution",
      highlights: [
        "No route or duty violations under the compressed limits",
        "Three buses were enough, but one was underused",
        "The benchmark uses fuller early trips to avoid late cleanup",
      ],
    },
  },
  {
    name: "Level 6 - Full Network",
    difficulty: "Hard",
    benchmark: "$8,100",
    demand: "82 riders",
    routeLimit: "70 min",
    dutyLimit: "4.5 hrs",
    intersections: "12 intersections",
    edgePickups: "16 road pickups",
    progressStars: 0,
    description: "The full prototype-scale network combines long corridors, dense clusters, and multiple reasonable fleet mixes",
    featuredRules: [
      "There are many feasible plans, but not many cheap ones",
      "Large buses only pay off when you structure routes around them",
      "This level rewards full-system thinking, not local fixes",
    ],
    gameDescription:
      "Full Network is the first map where the whole system matters at once with fleet composition, route structure, duty reuse, and benchmark discipline",
    pressureLabel: "Full System Tradeoffs",
    mapTitle: "Full Network Planning Map",
    mapBadge: "Many Feasible Plans",
    planningInfo:
      "This scenario is meant to feel like a real optimization puzzle because several plans will work, but the best ones eliminate empty movement and keep every purchased bus justified",
    objectives: [
      "Serve all 82 riders across the full graph",
      "Balance bus capacity, route structure, and multi-trip duty usage",
      "Beat the $8,100 benchmark with a complete system-level plan",
    ],
    stats: {
      selectedBus: "Coach H03",
      routeTime: "52 / 70 min",
      dutyTime: "3.5 / 4.0 hrs",
      load: "19 / 20",
      totalCost: "$7,240 / $8,100",
      remainingDemand: "31 riders",
    },
    results: {
      subtitle: "Full-network benchmark comparison",
      playerCost: "$8,260",
      optimalCost: "$7,690",
      gap: "7.4%",
      budget: "$8,100",
      fleet: "3 buses",
      starsEarned: 2,
      summary:
        "The plan solved the entire network with solid structure, but a small amount of empty travel on the outer roads kept it above the benchmark",
      highlights: [
        "All road demand cleared across the largest scenario",
        "Three buses handled the work without violating duty caps",
        "The benchmark trims cost by consolidating one outer-loop route",
      ],
    },
  },
];

const DEFAULT_LEVEL = LEVELS[0].name;

const LMSAApp = (() => {
  const state = {
    currentScreen: "landing",
    currentLevel: DEFAULT_LEVEL,
  };

  const dom = {};

  function starBand(filledCount) {
    return `${STAR_FULL.repeat(filledCount)}${STAR_EMPTY.repeat(3 - filledCount)}`;
  }

  function cacheDom() {
    dom.screens = Array.from(document.querySelectorAll(".screen"));
    dom.resultsSubtitle = document.getElementById("resultsSubtitle");
    dom.headerCurrentPage = document.getElementById("headerCurrentPage");
    dom.headerCurrentSubpage = document.getElementById("headerCurrentSubpage");
    dom.levelGrid = document.getElementById("levelGrid");
    dom.featuredLevelTitle = document.getElementById("featuredLevelTitle");
    dom.featuredLevelDescription = document.getElementById("featuredLevelDescription");
    dom.featuredBudget = document.getElementById("featuredBudget");
    dom.featuredDifficulty = document.getElementById("featuredDifficulty");
    dom.featuredDemand = document.getElementById("featuredDemand");
    dom.featuredRouteLimit = document.getElementById("featuredRouteLimit");
    dom.featuredRuleList = document.getElementById("featuredRuleList");
    dom.statSelectedBus = document.getElementById("statSelectedBus");
    dom.statRouteTime = document.getElementById("statRouteTime");
    dom.statDutyTime = document.getElementById("statDutyTime");
    dom.statLoad = document.getElementById("statLoad");
    dom.statTotalCost = document.getElementById("statTotalCost");
    dom.statRemainingDemand = document.getElementById("statRemainingDemand");
    dom.mapPanelTitle = document.getElementById("mapPanelTitle");
    dom.resultPlayerCost = document.getElementById("resultPlayerCost");
    dom.resultOptimalCost = document.getElementById("resultOptimalCost");
    dom.resultGap = document.getElementById("resultGap");
    dom.resultBudget = document.getElementById("resultBudget");
    dom.resultFleet = document.getElementById("resultFleet");
    dom.resultStars = document.getElementById("resultStars");
    dom.resultsSummaryText = document.getElementById("resultsSummaryText");
    dom.resultsHighlights = document.getElementById("resultsHighlights");
  }

  function getLevelData(levelName) {
    return LEVELS.find((level) => level.name === levelName) || LEVELS[0];
  }

  function escapeHtml(value) {
    return String(value)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#39;");
  }

  function renderBulletList(listElement, items) {
    if (!listElement) {
      return;
    }

    listElement.innerHTML = items.map((item) => `<li>${escapeHtml(item)}</li>`).join("");
  }

  function renderFeaturedLevel() {
    const level = getLevelData(DEFAULT_LEVEL);

    if (dom.featuredLevelTitle) {
      dom.featuredLevelTitle.textContent = level.name;
    }

    if (dom.featuredLevelDescription) {
      dom.featuredLevelDescription.textContent = level.description;
    }

    if (dom.featuredBudget) {
      dom.featuredBudget.textContent = level.benchmark;
    }

    if (dom.featuredDifficulty) {
      dom.featuredDifficulty.textContent = level.difficulty;
    }

    if (dom.featuredDemand) {
      dom.featuredDemand.textContent = level.demand;
    }

    if (dom.featuredRouteLimit) {
      dom.featuredRouteLimit.textContent = level.routeLimit;
    }

    renderBulletList(dom.featuredRuleList, level.featuredRules);
  }

  function renderLevelGrid() {
    if (!dom.levelGrid) {
      return;
    }

    dom.levelGrid.innerHTML = LEVELS.map(
      (level) => `
        <article class="level-card panel">
          <div class="level-card__top">
            <span class="pill">${escapeHtml(level.difficulty)}</span>
            <span class="stars">Earned: ${starBand(level.progressStars)}</span>
          </div>
          <h3>${escapeHtml(level.name)}</h3>
          <p>${escapeHtml(level.description)}</p>
          <div class="level-card__tags">
            <span class="level-tag">${escapeHtml(level.intersections)}</span>
            <span class="level-tag">${escapeHtml(level.edgePickups)}</span>
          </div>
          <div class="level-card__meta">
            <div class="meta-box">
              <span>Benchmark</span>
              <strong>${escapeHtml(level.benchmark)}</strong>
            </div>
            <div class="meta-box">
              <span>Demand</span>
              <strong>${escapeHtml(level.demand)}</strong>
            </div>
            <div class="meta-box">
              <span>Route Limit</span>
              <strong>${escapeHtml(level.routeLimit)}</strong>
            </div>
            <div class="meta-box">
              <span>Duty Window</span>
              <strong>${escapeHtml(level.dutyLimit)}</strong>
            </div>
          </div>
          <button class="button button--primary level-open" type="button" data-level="${escapeHtml(level.name)}">Open</button>
        </article>
      `,
    ).join("");
  }

  function splitLevelHeader(levelName) {
    const [headerLabel, ...headerRemainder] = String(levelName).split(" - ");

    return {
      headerLabel: headerLabel.trim(),
      headerSubpage: headerRemainder.join(" - ").trim(),
    };
  }

  function updateHeaderNavigation(topSection, screenTitle, options = {}) {
    const headerLabel = options.headerLabel || topSection;
    const headerSubpage = options.headerSubpage || (screenTitle !== topSection ? screenTitle : "");
    const forceShowAllNav = Boolean(options.forceShowAllNav);

    if (dom.headerCurrentPage) {
      dom.headerCurrentPage.textContent = headerLabel;
    }

    if (dom.headerCurrentSubpage) {
      dom.headerCurrentSubpage.textContent = headerSubpage;
      dom.headerCurrentSubpage.hidden = !headerSubpage;
      dom.headerCurrentSubpage.parentElement?.classList.toggle("header-current--level", Boolean(headerSubpage));
    }

    document.querySelectorAll("[data-nav-section]").forEach((button) => {
      button.hidden = !forceShowAllNav && button.dataset.navSection === topSection;
    });
  }

  function showScreen(screenId, options = {}) {
    dom.screens.forEach((screen) => {
      const isActive = screen.id === screenId;
      screen.classList.toggle("screen--active", isActive);
      screen.hidden = !isActive;
    });

    const activeScreen = document.getElementById(screenId);
    let screenTitle = activeScreen?.dataset.screenTitle || GAME_NAME;
    let topSection = activeScreen?.dataset.topSection || screenTitle;
    let headerLabel = topSection;
    let headerSubpage = screenTitle !== topSection ? screenTitle : "";
    let forceShowAllNav = false;

    if (screenId === "game") {
      const levelHeader = splitLevelHeader(state.currentLevel);
      screenTitle = state.currentLevel;
      topSection = state.currentLevel;
      headerLabel = levelHeader.headerLabel;
      headerSubpage = levelHeader.headerSubpage;
      forceShowAllNav = true;
    }

    state.currentScreen = screenId;
    document.title = `${GAME_NAME} | ${screenTitle}`;
    updateHeaderNavigation(topSection, screenTitle, { headerLabel, headerSubpage, forceShowAllNav });

    if (!options.suppressScroll) {
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
  }

  function setCurrentLevel(levelName) {
    const level = getLevelData(levelName);
    state.currentLevel = level.name;

    if (dom.resultsSubtitle) {
      dom.resultsSubtitle.textContent = `${level.name} | ${level.results.subtitle}`;
    }

    if (dom.mapPanelTitle) {
      dom.mapPanelTitle.textContent = level.mapTitle;
    }

    if (dom.statSelectedBus) {
      dom.statSelectedBus.textContent = level.stats.selectedBus;
    }

    if (dom.statRouteTime) {
      dom.statRouteTime.textContent = level.stats.routeTime;
    }

    if (dom.statDutyTime) {
      dom.statDutyTime.textContent = level.stats.dutyTime;
    }

    if (dom.statLoad) {
      dom.statLoad.textContent = level.stats.load;
    }

    if (dom.statTotalCost) {
      dom.statTotalCost.textContent = level.stats.totalCost;
    }

    if (dom.statRemainingDemand) {
      dom.statRemainingDemand.textContent = level.stats.remainingDemand;
    }

    if (dom.resultPlayerCost) {
      dom.resultPlayerCost.textContent = level.results.playerCost;
    }

    if (dom.resultOptimalCost) {
      dom.resultOptimalCost.textContent = level.results.optimalCost;
    }

    if (dom.resultGap) {
      dom.resultGap.textContent = level.results.gap;
    }

    if (dom.resultBudget) {
      dom.resultBudget.textContent = level.results.budget;
    }

    if (dom.resultFleet) {
      dom.resultFleet.textContent = level.results.fleet;
    }

    if (dom.resultStars) {
      dom.resultStars.textContent = starBand(level.results.starsEarned);
    }

    if (dom.resultsSummaryText) {
      dom.resultsSummaryText.textContent = level.results.summary;
    }

    renderBulletList(dom.resultsHighlights, level.results.highlights);
  }

  function launchLevel(levelName) {
    const level = getLevelData(levelName);
    setCurrentLevel(level.name);
    showScreen("game");
  }

  function highlightPanel(panelId) {
    const panel = document.getElementById(panelId);

    if (!panel) {
      return;
    }

    document.querySelectorAll(".info-card.is-highlighted").forEach((card) => {
      card.classList.remove("is-highlighted");
    });

    panel.classList.add("is-highlighted");
    panel.scrollIntoView({ behavior: "smooth", block: "center" });

    window.setTimeout(() => {
      panel.classList.remove("is-highlighted");
    }, 1800);
  }

  function applyGameConsoleReferences() {
    const gameScreen = document.getElementById("game");

    if (!gameScreen) {
      return;
    }

    gameScreen.querySelectorAll(".console-ref").forEach((element) => {
      element.classList.remove("console-ref");
      element.removeAttribute("data-ref");
    });

    Array.from(document.querySelectorAll(GAME_CONSOLE_REF_SELECTORS)).forEach((element, index) => {
      if (element.dataset[CONSOLE_REF_HIDDEN_ATTRIBUTE] === "true" || element.hidden) {
        return;
      }

      element.classList.add("console-ref");
      element.dataset.ref = String(index + 1);
    });
  }

  function bindScreenNavigation() {
    document.querySelectorAll("[data-screen-target]").forEach((button) => {
      button.addEventListener("click", () => {
        const targetScreen = button.dataset.screenTarget;
        const focusPanel = button.dataset.focusPanel;

        showScreen(targetScreen);

        if (focusPanel) {
          window.setTimeout(() => {
            highlightPanel(focusPanel);
          }, 180);
        }
      });
    });
  }

  function bindLevelSelection() {
    document.addEventListener("click", (event) => {
      const levelButton = event.target.closest(".level-open, [data-launch-level]");

      if (!levelButton) {
        return;
      }

      const levelName = levelButton.dataset.level || levelButton.dataset.launchLevel || DEFAULT_LEVEL;
      launchLevel(levelName);
    });
  }

  function bindGameActions() {
    const startGameButton = document.getElementById("startGameButton");
    const dispatchRouteButton = document.getElementById("dispatchRouteButton");
    const dispatchFleetButton = document.getElementById("dispatchFleetButton");
    const submitSolutionButton = document.getElementById("submitSolutionButton");
    const retryLevelButton = document.getElementById("retryLevelButton");

    startGameButton?.addEventListener("click", () => {
      launchLevel(DEFAULT_LEVEL);
    });

    dispatchRouteButton?.addEventListener("click", () => {});

    dispatchFleetButton?.addEventListener("click", () => {
      window.setTimeout(() => {
        showScreen("results");
      }, 220);
    });

    submitSolutionButton?.addEventListener("click", () => {});

    retryLevelButton?.addEventListener("click", () => {
      setCurrentLevel(state.currentLevel);
      showScreen("game");
    });
  }

  function bindPlaceholderButtons() {
    document.querySelectorAll(".js-placeholder-action").forEach((button) => {
      button.addEventListener("click", () => {});
    });
  }

  function bindSettings() {
    const settingsForm = document.getElementById("settingsForm");
    const resetSettingsButton = document.getElementById("resetSettingsButton");

    settingsForm?.addEventListener("submit", (event) => {
      event.preventDefault();
      showScreen("menu");
    });

    resetSettingsButton?.addEventListener("click", () => {});
  }

  function init() {
    document.body.dataset.theme = "lehigh-university";
    cacheDom();
    renderFeaturedLevel();
    renderLevelGrid();
    setCurrentLevel(state.currentLevel);
    applyGameConsoleReferences();
    bindScreenNavigation();
    bindLevelSelection();
    bindGameActions();
    bindPlaceholderButtons();
    bindSettings();
    showScreen(state.currentScreen, { suppressScroll: true });
  }

  return { init };
})();

document.addEventListener("DOMContentLoaded", LMSAApp.init);

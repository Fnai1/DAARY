// DAARY 2.0 — Acoustic Studio Console Frontend + Bilingual i18n (EN default / RU) + Dual-Stem Vocal Guide

const I18N = {
  en: {
    pageTitle: "DAARY — Local Karaoke Studio",
    brandSub: "Karaoke Studio",
    navLibrary: "Library",
    navPlayer: "Player",
    navCreate: "Create Karaoke",
    langLabel: "Language",
    statusLibrary: "Library",
    statusModelsLabel: "AI Models",
    statusChecking: "Checking...",
    statusOfflineOk: "Offline OK",
    statusDspOnly: "DSP Only",
    statusNoConn: "Offline",
    statusStorage: "SQLite • Local",
    catalogHeading: "My Library",
    catalogSub: "All instrumentals, vocal guides, and synced lyrics are stored locally next to the app.",
    btnAddTrack: "Add Track",
    searchPlaceholder: "Search by title or artist...",
    fieldAll: "All fields",
    fieldTitle: "Title",
    fieldArtist: "Artist",
    fieldGenre: "Genre",
    allGenres: "All genres",
    emptyTitle: "Your library is empty",
    emptyBody: "Upload any song in MP3, WAV, FLAC, or OGG — DAARY will separate vocals offline for the vocal guide and sync lyrics word-by-word.",
    btnEmptyAdd: "Add your first track",
    noMatchesTitle: "Nothing found",
    noMatchesBody: "Try adjusting your search query or resetting the genre filter.",
    btnResetFilters: "Reset filters",
    foundPrefix: "Found",
    thTrack: "Track",
    thArtist: "Artist",
    thGenre: "Genre",
    thMode: "Mode",
    thDuration: "Duration",
    thActions: "Actions",
    modeAi: "Studio AI",
    modeFast: "Fast DSP",
    btnSing: "Sing",
    btnPause: "Pause",
    btnEditTitle: "Edit metadata",
    btnDeleteTitle: "Delete track",
    confirmDelete: "Delete «{title}» from your library and disk?",
    playerEmptyTitle: "Select a song from your library",
    playerEmptySub: "Click «Sing» on any track or upload a new song",
    playerEmptyLyrics: "Choose a track in your library to start singing",
    btnEditLrc: "Edit LRC",
    btnDownloadZip: "Download ZIP",
    playerShortcuts: "Space — pause • ← / → — seek 5s • V — vocal guide",
    formatDualStem: "OGG Instrumental + Vocal Guide",
    formatInstOnly: "Instrumental (no vocal track)",
    btnStopTitle: "Stop",
    vocalToggleTitle: "Toggle vocal guide (V)",
    vocalGuideLabel: "Vocal Guide",
    vocalUnavailable: "No separate vocal track is available for this song",
    syncLabel: "Sync",
    syncMinus: "−0.1s",
    syncPlus: "+0.1s",
    syncMinusTitle: "Lyrics 100 ms earlier",
    syncPlusTitle: "Lyrics 100 ms later",
    secUnit: "s",
    lightingLabel: "Light",
    themeStudio: "Studio",
    themeLamp: "Lamp",
    themeNight: "Night",
    introLabel: "Intro",
    introIn: "Intro in {n}...",
    breakLabel: "Instrumental break ({n}s)",
    uploadHeading: "Create Karaoke",
    uploadSub: "Upload an audio track up to 50 MB. The temporary source file is automatically deleted after creating the instrumental and vocal guide.",
    dropzoneTitle: "Drop WAV, MP3, FLAC, or OGG here",
    dropzoneSub: "or click to browse from your computer (\"Artist - Title\" filenames auto-fill)",
    dropzoneSelected: "Selected ({size} MB) — click to replace",
    lblTitle: "Track title",
    lblArtist: "Artist",
    lblGenre: "Genre",
    lblMode: "Processing mode",
    lblSongLang: "Song language",
    lblLyrics: "Lyrics (optional — paste text so Whisper aligns every word accurately to vocals)",
    phTitle: "e.g. Summer Night",
    phArtist: "e.g. Midnight Band",
    phGenre: "Pop / Rock / Jazz",
    defaultGenre: "Pop",
    fallbackGenre: "Other",
    optModeAi: "Studio AI (MDX-Net + Whisper LRC)",
    optModeFast: "Fast DSP (CPU Mid-Side)",
    optLangAuto: "Auto-detect",
    phLyrics: "Paste lyrics line by line, or leave empty for automatic speech recognition...",
    btnCreateKaraoke: "Create Karaoke",
    btnCancel: "Cancel",
    btnSave: "Save",
    btnSaveLrc: "Save LRC",
    btnOk: "OK",
    modalEditTrack: "Edit Track",
    modalEditLrc: "Edit .LRC Lyrics",
    lrcFormatHtml: "Line format: <code>[mm:ss.xx] Lyric line</code> or word tags <code>&lt;mm:ss.xx&gt;Word</code>",
    stageSending: "Sending file to local engine...",
    stageQueued: "Preparing job...",
    stageParse: "Step 1/3: Decoding audio...",
    stageSeparate: "Step 2/3: Separating vocals (MDX-Net ONNX / DSP)...",
    stageLrc: "Step 3/3: Syncing lyrics (Whisper LRC)...",
    stageDone: "Done! Opening karaoke player...",
    stageFailed: "Processing failed",
    errCatalogTitle: "Failed to load library",
    errCatalogMsg: "Please try refreshing the screen.",
    errSaveMetaTitle: "Failed to save changes",
    errDeleteTitle: "Failed to delete track",
    errPlaybackTitle: "Playback error",
    errPlaybackMsg: "Could not start audio playback.",
    errOpenTrackTitle: "Could not open track",
    errOpenTrackMsg: "Check that the audio file exists on disk.",
    errAudioStream: "Failed to load instrumental audio stream",
    errZipTitle: "Download failed",
    errZipMsg: "Could not build ZIP archive",
    errSaveLrcTitle: "Failed to save LRC",
    errNoFileTitle: "No file selected",
    errNoFileMsg: "Choose an audio file in WAV, MP3, FLAC, or OGG format.",
    errProcessTitle: "Audio processing error",
    errProcessMsg: "Could not process the selected file.",
    errPollTitle: "Lost connection to engine",
    errPollMsg: "Please try again.",
    errUploadTitle: "Upload failed",
    errUploadMsg: "Check the file format and size.",
  },
  ru: {
    pageTitle: "DAARY — Локальная караоке-студия",
    brandSub: "Караоке-студия",
    navLibrary: "Каталог",
    navPlayer: "Плеер",
    navCreate: "Создать караоке",
    langLabel: "Язык",
    statusLibrary: "Библиотека",
    statusModelsLabel: "AI-модели",
    statusChecking: "Проверка...",
    statusOfflineOk: "Офлайн OK",
    statusDspOnly: "Только ЦОС",
    statusNoConn: "Нет связи",
    statusStorage: "SQLite • локально",
    catalogHeading: "Моя библиотека",
    catalogSub: "Все минусовки, вокальные подсказки и тексты хранятся локально в папке приложения.",
    btnAddTrack: "Добавить трек",
    searchPlaceholder: "Поиск по названию или исполнителю...",
    fieldAll: "Везде",
    fieldTitle: "Название",
    fieldArtist: "Исполнитель",
    fieldGenre: "Жанр",
    allGenres: "Все жанры",
    emptyTitle: "Библиотека пока пуста",
    emptyBody: "Загрузите песню в формате MP3, WAV, FLAC или OGG — DAARY офлайн отделит вокал для подсказки и синхронизирует текст по словам.",
    btnEmptyAdd: "Добавить первый трек",
    noMatchesTitle: "Ничего не найдено",
    noMatchesBody: "Попробуйте изменить поисковый запрос или сбросить фильтр по жанру.",
    btnResetFilters: "Сбросить фильтры",
    foundPrefix: "Найдено",
    thTrack: "Композиция",
    thArtist: "Исполнитель",
    thGenre: "Жанр",
    thMode: "Режим",
    thDuration: "Длительность",
    thActions: "Действия",
    modeAi: "Студийный AI",
    modeFast: "Быстрый ЦОС",
    btnSing: "Петь",
    btnPause: "Пауза",
    btnEditTitle: "Редактировать метаданные",
    btnDeleteTitle: "Удалить трек",
    confirmDelete: "Удалить «{title}» из библиотеки и с диска?",
    playerEmptyTitle: "Выберите композицию в каталоге",
    playerEmptySub: "Нажмите «Петь» на любом треке или загрузите новую песню",
    playerEmptyLyrics: "Выберите трек в каталоге, чтобы начать петь",
    btnEditLrc: "Редактор LRC",
    btnDownloadZip: "Скачать ZIP",
    playerShortcuts: "Пробел — пауза • ← / → — перемотка 5с • V — подсказка вокала",
    formatDualStem: "OGG Минус + Подсказка вокала",
    formatInstOnly: "Минус (без дорожки вокала)",
    btnStopTitle: "Стоп",
    vocalToggleTitle: "Включить / выключить подсказку вокала (клавиша V)",
    vocalGuideLabel: "Подсказка вокала",
    vocalUnavailable: "Для этого трека нет отдельной вокальной дорожки",
    syncLabel: "Синхр.",
    syncMinus: "−0.1с",
    syncPlus: "+0.1с",
    syncMinusTitle: "Текст раньше на 0.1 с",
    syncPlusTitle: "Текст позже на 0.1 с",
    secUnit: "с",
    lightingLabel: "Свет",
    themeStudio: "Студия",
    themeLamp: "Лампа",
    themeNight: "Ночь",
    introLabel: "Вступление",
    introIn: "Вступление через {n}...",
    breakLabel: "Проигрыш ({n} с)",
    uploadHeading: "Создать караоке",
    uploadSub: "Загрузите трек до 50 МБ. Исходный файл автоматически удалится после создания минусовки и вокальной подсказки.",
    dropzoneTitle: "Перетащите WAV, MP3, FLAC или OGG сюда",
    dropzoneSub: "или нажмите, чтобы выбрать файл на компьютере (имя вида «Исполнитель - Название» заполнится само)",
    dropzoneSelected: "Выбран файл ({size} МБ) — нажмите, чтобы заменить",
    lblTitle: "Название композиции",
    lblArtist: "Исполнитель",
    lblGenre: "Жанр",
    lblMode: "Режим обработки",
    lblSongLang: "Язык песни",
    lblLyrics: "Текст песни (необязательно — если вставить, Whisper точно привяжет каждое слово к вокалу)",
    phTitle: "Например: Летняя ночь",
    phArtist: "Например: Кино",
    phGenre: "Поп / Рок / Джаз",
    defaultGenre: "Поп",
    fallbackGenre: "Другое",
    optModeAi: "Студийный AI (MDX-Net + Whisper LRC)",
    optModeFast: "Быстрый ЦОС (Mid-Side на ЦП)",
    optLangAuto: "Автоопределение",
    phLyrics: "Вставьте текст по строкам или оставьте пустым для автоматического распознавания речи...",
    btnCreateKaraoke: "Создать караоке",
    btnCancel: "Отмена",
    btnSave: "Сохранить",
    btnSaveLrc: "Сохранить LRC",
    btnOk: "Понятно",
    modalEditTrack: "Редактировать трек",
    modalEditLrc: "Редактор разметки .LRC",
    lrcFormatHtml: "Формат строк: <code>[мм:сс.xx] Текст строки</code> или пословные теги <code>&lt;мм:сс.xx&gt;Слово</code>",
    stageSending: "Передача файла в локальный движок...",
    stageQueued: "Подготовка задачи...",
    stageParse: "Этап 1/3: Декодирование аудио...",
    stageSeparate: "Этап 2/3: Отделение вокала (MDX-Net ONNX / ЦОС)...",
    stageLrc: "Этап 3/3: Синхронизация текста (Whisper LRC)...",
    stageDone: "Готово! Открываем караоке-плеер...",
    stageFailed: "Ошибка обработки",
    errCatalogTitle: "Не удалось загрузить каталог",
    errCatalogMsg: "Попробуйте обновить экран.",
    errSaveMetaTitle: "Не удалось сохранить изменения",
    errDeleteTitle: "Не удалось удалить трек",
    errPlaybackTitle: "Ошибка воспроизведения",
    errPlaybackMsg: "Не удалось запустить аудиопоток.",
    errOpenTrackTitle: "Не удалось открыть композицию",
    errOpenTrackMsg: "Проверьте целостность файла на диске.",
    errAudioStream: "Не удалось загрузить аудиопоток минусовки",
    errZipTitle: "Ошибка скачивания",
    errZipMsg: "Не удалось сформировать ZIP-архив",
    errSaveLrcTitle: "Не удалось сохранить LRC",
    errNoFileTitle: "Файл не выбран",
    errNoFileMsg: "Выберите аудиофайл в формате WAV, MP3, FLAC или OGG.",
    errProcessTitle: "Ошибка обработки аудио",
    errProcessMsg: "Не удалось обработать выбранный файл.",
    errPollTitle: "Потеряна связь с движком",
    errPollMsg: "Повторите попытку.",
    errUploadTitle: "Ошибка загрузки",
    errUploadMsg: "Проверьте формат и размер файла.",
  },
};

function getSavedLang() {
  try {
    const saved = localStorage.getItem("daary_lang");
    if (saved === "ru" || saved === "en") return saved;
  } catch (_) {}
  return "en";
}

const state = {
  lang: getSavedLang(),
  currentScreen: "catalog",
  tracksTotalInDb: 0,
  lastStatusData: null,
  currentBundle: null,
  hasVocals: false,
  vocalLevel: 0,       // 0..100
  lastVocalLevel: 35,  // remembered for quick V-key toggle
  lrcLines: [],
  activeLrcIdx: -2,
  lrcRafId: null,
  lrcOffsetSec: 0.15,
  audioCtx: null,
  instGain: null,
  vocalGain: null,
  analyser: null,
  animFrame: null,
  activePollId: null,
  loadToken: 0,
  lastVocalResyncAt: 0,
};

function t(key, vars = {}) {
  const dict = I18N[state.lang] || I18N.en;
  let text = dict[key] !== undefined ? dict[key] : (I18N.en[key] || key);
  for (const [k, v] of Object.entries(vars)) {
    text = text.replace(`{${k}}`, String(v));
  }
  return text;
}

function pluralTracks(n) {
  if (state.lang === "ru") {
    const mod10 = n % 10;
    const mod100 = n % 100;
    if (mod10 === 1 && mod100 !== 11) return `${n} трек`;
    if (mod10 >= 2 && mod10 <= 4 && (mod100 < 12 || mod100 > 14)) return `${n} трека`;
    return `${n} треков`;
  }
  return n === 1 ? "1 track" : `${n} tracks`;
}

const audioInst = document.getElementById("audioInst");
const audioVocal = document.getElementById("audioVocal");

const SVG_ICONS = {
  play: `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="6 3 20 12 6 21 6 3"/></svg>`,
  edit: `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round"><path d="M17 3a2.85 2.83 0 1 1 4 4L7.5 20.5 2 22l1.5-5.5Z"/></svg>`,
  trash: `<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round"><path d="M3 6h18"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6"/><path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>`,
};

function applyLanguage(lang) {
  state.lang = lang === "ru" ? "ru" : "en";
  try {
    localStorage.setItem("daary_lang", state.lang);
  } catch (_) {}

  document.documentElement.lang = state.lang;
  document.title = t("pageTitle");

  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.lang === state.lang);
  });

  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((el) => {
    el.placeholder = t(el.dataset.i18nPlaceholder);
  });
  document.querySelectorAll("[data-i18n-title]").forEach((el) => {
    el.title = t(el.dataset.i18nTitle);
  });

  const lrcSub = document.getElementById("lrcFormatSub");
  if (lrcSub) lrcSub.innerHTML = t("lrcFormatHtml");

  // Update default genre field only if user hasn't customized it
  const genreInput = document.getElementById("upGenre");
  if (genreInput && (genreInput.value === "Pop" || genreInput.value === "Поп")) {
    genreInput.value = t("defaultGenre");
  }

  // Re-render dynamic elements in new language
  if (upFileInput.files && upFileInput.files.length) {
    const sizeMb = (upFileInput.files[0].size / (1024 * 1024)).toFixed(2);
    document.getElementById("dropzoneSub").textContent = t("dropzoneSelected", { size: sizeMb });
  } else {
    resetDropzoneUI();
  }

  renderStatusFromCache();
  updateSyncLabel();
  setPlayButtonState(!audioInst.paused && Boolean(state.currentBundle));
  if (state.currentBundle) {
    updatePlayerHeader();
    updateVocalGuideUI();
    state.activeLrcIdx = -2;
    updateLrcDisplay(audioInst.currentTime || 0);
  } else {
    resetPlayerUI();
  }
  loadCatalog();
}

async function apiFetch(url, options = {}) {
  const res = await fetch(url, options);
  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const data = await res.json();
      detail = data.detail || detail;
    } catch (_) {}
    throw { status: res.status, message: detail };
  }
  return res.json();
}

function escapeHtml(str) {
  return String(str || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function formatDuration(sec) {
  const s = Math.max(0, Math.floor(sec || 0));
  const m = Math.floor(s / 60);
  const r = s % 60;
  return `${String(m).padStart(2, "0")}:${String(r).padStart(2, "0")}`;
}

function showError(title, message) {
  document.getElementById("errorTitle").textContent = title;
  document.getElementById("errorMessage").textContent = message;
  document.getElementById("modal-error").classList.remove("hidden");
}

function setScreen(screenId) {
  state.currentScreen = screenId;
  document.querySelectorAll(".screen").forEach((el) => el.classList.remove("active"));
  document.getElementById(`screen-${screenId}`).classList.add("active");
  document.querySelectorAll(".nav-item").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.screen === screenId);
  });
  if (screenId === "catalog") {
    loadCatalog();
  }
}

// ---------- System Status ----------
function renderStatusFromCache() {
  document.getElementById("statusTrackCount").textContent = pluralTracks(state.tracksTotalInDb);
  const pill = document.getElementById("statusModels");
  if (!state.lastStatusData) {
    pill.textContent = t("statusChecking");
    return;
  }
  const mdxOk = state.lastStatusData.models_ready && state.lastStatusData.models_ready.mdx;
  const whisperOk = state.lastStatusData.models_ready && state.lastStatusData.models_ready.whisper;
  if (mdxOk && whisperOk) {
    pill.textContent = t("statusOfflineOk");
    pill.classList.remove("warn");
  } else {
    pill.textContent = t("statusDspOnly");
    pill.classList.add("warn");
  }
}

async function loadSystemStatus() {
  try {
    const data = await apiFetch("/api/v1/system/status");
    state.tracksTotalInDb = data.track_count || 0;
    state.lastStatusData = data;
    renderStatusFromCache();
  } catch (_) {
    document.getElementById("statusModels").textContent = t("statusNoConn");
  }
}

// ---------- Screen 1: Catalog ----------
async function loadCatalog() {
  const q = document.getElementById("searchQuery").value.trim();
  const field = document.getElementById("searchField").value;
  const genre = document.getElementById("filterGenre").value;

  const params = new URLSearchParams({ q, field });
  if (genre && genre !== "__all__") params.set("genre", genre);

  try {
    const data = await apiFetch(`/api/v1/tracks?${params.toString()}`);

    const genreSelect = document.getElementById("filterGenre");
    const prevGenre = genreSelect.value;
    genreSelect.innerHTML = `<option value="__all__">${escapeHtml(t("allGenres"))}</option>`;
    (data.genres || []).forEach((g) => {
      const opt = document.createElement("option");
      opt.value = g;
      opt.textContent = g;
      genreSelect.appendChild(opt);
    });
    if ([...genreSelect.options].some((o) => o.value === prevGenre)) {
      genreSelect.value = prevGenre;
    }

    const hasFilters = Boolean(q || (genre && genre !== "__all__"));
    const isCompletelyEmpty = data.total === 0 && !hasFilters;
    const isNoMatches = data.total === 0 && hasFilters;

    document.getElementById("catalogToolbar").classList.toggle("hidden", isCompletelyEmpty);
    document.getElementById("catalogEmptyState").classList.toggle("hidden", !isCompletelyEmpty);
    document.getElementById("catalogNoMatches").classList.toggle("hidden", !isNoMatches);
    document.getElementById("catalogTableWrap").classList.toggle("hidden", data.total === 0);

    document.getElementById("catalogCount").textContent = `${t("foundPrefix")}: ${pluralTracks(data.total)}`;
    const tbody = document.getElementById("catalogBody");
    tbody.innerHTML = "";

    data.items.forEach((trItem) => {
      const tr = document.createElement("tr");
      const modeBadge = trItem.mode === "ai"
        ? `<span class="pill pill-ai">${escapeHtml(t("modeAi"))}</span>`
        : `<span class="pill">${escapeHtml(t("modeFast"))}</span>`;
      tr.innerHTML = `
        <td class="track-title-cell">${escapeHtml(trItem.title)}</td>
        <td class="muted">${escapeHtml(trItem.artist)}</td>
        <td><span class="pill">${escapeHtml(trItem.genre)}</span></td>
        <td>${modeBadge}</td>
        <td class="tabular muted">${formatDuration(trItem.duration_sec)}</td>
        <td class="col-actions">
          <div class="row-actions">
            <button class="btn btn-primary btn-sm" data-play="${trItem.track_id}">
              ${SVG_ICONS.play}<span>${escapeHtml(t("btnSing"))}</span>
            </button>
            <button class="btn btn-icon-subtle" data-edit="${trItem.track_id}"
              data-title="${escapeHtml(trItem.title)}"
              data-artist="${escapeHtml(trItem.artist)}"
              data-genre="${escapeHtml(trItem.genre)}"
              title="${escapeHtml(t("btnEditTitle"))}">${SVG_ICONS.edit}</button>
            <button class="btn btn-icon-danger" data-del="${trItem.track_id}"
              data-title="${escapeHtml(trItem.title)}"
              title="${escapeHtml(t("btnDeleteTitle"))}">${SVG_ICONS.trash}</button>
          </div>
        </td>
      `;
      tbody.appendChild(tr);
    });

    tbody.querySelectorAll("[data-play]").forEach((btn) => {
      btn.addEventListener("click", () => openTrackInPlayer(Number(btn.dataset.play)));
    });
    tbody.querySelectorAll("[data-edit]").forEach((btn) => {
      btn.addEventListener("click", () => openEditTrackModal(btn.dataset));
    });
    tbody.querySelectorAll("[data-del]").forEach((btn) => {
      btn.addEventListener("click", () => deleteTrackById(Number(btn.dataset.del), btn.dataset.title));
    });
  } catch (err) {
    showError(t("errCatalogTitle"), err.message || t("errCatalogMsg"));
  }
}

function openEditTrackModal(ds) {
  document.getElementById("editTrackId").value = ds.edit;
  document.getElementById("editTrackTitle").value = ds.title || "";
  document.getElementById("editTrackArtist").value = ds.artist || "";
  document.getElementById("editTrackGenre").value = ds.genre || t("fallbackGenre");
  document.getElementById("modal-edit-track").classList.remove("hidden");
}

document.getElementById("editTrackForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  const trackId = Number(document.getElementById("editTrackId").value);
  const title = document.getElementById("editTrackTitle").value.trim();
  const artist = document.getElementById("editTrackArtist").value.trim();
  const genre = document.getElementById("editTrackGenre").value.trim();
  try {
    const res = await apiFetch(`/api/v1/tracks/${trackId}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, artist, genre }),
    });
    if (state.currentBundle && state.currentBundle.track.track_id === trackId) {
      state.currentBundle.track = res.track;
      updatePlayerHeader();
    }
    document.getElementById("modal-edit-track").classList.add("hidden");
    loadCatalog();
  } catch (err) {
    showError(t("errSaveMetaTitle"), err.message);
  }
});

async function deleteTrackById(trackId, title) {
  if (!confirm(t("confirmDelete", { title: title || `#${trackId}` }))) return;
  try {
    await apiFetch(`/api/v1/tracks/${trackId}`, { method: "DELETE" });
    if (state.currentBundle && state.currentBundle.track.track_id === trackId) {
      stopPlayback();
      state.currentBundle = null;
      resetPlayerUI();
    }
    await loadSystemStatus();
    await loadCatalog();
  } catch (err) {
    showError(t("errDeleteTitle"), err.message);
  }
}

// ---------- Screen 2: Dual-Stem Synced Karaoke Player ----------
function ensureAudioGraph() {
  if (state.audioCtx) return;
  const AudioCtx = window.AudioContext || window.webkitAudioContext;
  state.audioCtx = new AudioCtx();

  const instSrc = state.audioCtx.createMediaElementSource(audioInst);
  const vocalSrc = state.audioCtx.createMediaElementSource(audioVocal);

  state.instGain = state.audioCtx.createGain();
  state.vocalGain = state.audioCtx.createGain();
  state.analyser = state.audioCtx.createAnalyser();
  state.analyser.fftSize = 128;

  instSrc.connect(state.instGain);
  state.instGain.connect(state.analyser);
  state.analyser.connect(state.audioCtx.destination);

  vocalSrc.connect(state.vocalGain);
  state.vocalGain.connect(state.audioCtx.destination);

  applyGainLevels();
  startVisualizerLoop();
}

function applyGainLevels() {
  const master = Number(document.getElementById("volumeBar").value);
  const vocalRatio = state.hasVocals ? state.vocalLevel / 100 : 0;
  if (state.instGain) {
    state.instGain.gain.value = master;
  } else {
    audioInst.volume = master;
  }
  if (state.vocalGain) {
    state.vocalGain.gain.value = master * vocalRatio;
  } else {
    audioVocal.volume = master * vocalRatio;
  }
}

function updateVocalGuideUI() {
  const box = document.getElementById("vocalGuideBox");
  const slider = document.getElementById("vocalGuideBar");
  const toggleBtn = document.getElementById("btnVocalToggle");
  const pctLabel = document.getElementById("vocalGuidePct");

  const enabled = Boolean(state.currentBundle && state.hasVocals);
  box.classList.toggle("is-disabled", !enabled);
  slider.disabled = !enabled;
  toggleBtn.disabled = !enabled;

  if (!enabled) {
    slider.value = "0";
    pctLabel.textContent = "—";
    pctLabel.classList.remove("active");
    toggleBtn.classList.remove("active");
    box.title = state.currentBundle ? t("vocalUnavailable") : "";
    return;
  }

  box.title = "";
  slider.value = String(state.vocalLevel);
  pctLabel.textContent = `${state.vocalLevel}%`;
  const isOn = state.vocalLevel > 0;
  pctLabel.classList.toggle("active", isOn);
  toggleBtn.classList.toggle("active", isOn);
  applyGainLevels();
}

function setVocalLevel(level) {
  const clamped = Math.max(0, Math.min(100, Math.round(Number(level) || 0)));
  if (clamped > 0) state.lastVocalLevel = clamped;
  state.vocalLevel = clamped;
  updateVocalGuideUI();
}

function toggleVocalGuide() {
  if (!state.currentBundle || !state.hasVocals) return;
  if (state.vocalLevel > 0) {
    setVocalLevel(0);
  } else {
    setVocalLevel(state.lastVocalLevel > 0 ? state.lastVocalLevel : 35);
  }
}

function startVisualizerLoop() {
  const canvas = document.getElementById("visualizerCanvas");
  const ctx = canvas.getContext("2d");
  const bufferLength = state.analyser.frequencyBinCount;
  const dataArray = new Uint8Array(bufferLength);

  function draw() {
    state.animFrame = requestAnimationFrame(draw);
    state.analyser.getByteFrequencyData(dataArray);
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    const bars = Math.min(48, bufferLength);
    const gap = 5;
    const barW = (canvas.width - gap * bars) / bars;
    for (let i = 0; i < bars; i++) {
      const val = dataArray[i] / 255;
      const h = Math.max(3, val * (canvas.height - 10));
      const grad = ctx.createLinearGradient(0, canvas.height - h, 0, canvas.height);
      grad.addColorStop(0, "#F7BE63");
      grad.addColorStop(0.55, "#F0A53B");
      grad.addColorStop(1, "rgba(140, 88, 32, 0.25)");
      ctx.fillStyle = grad;
      const x = i * (barW + gap) + 3;
      ctx.fillRect(x, canvas.height - h, barW, h);
    }
  }
  draw();
}

function buildLineWords(line) {
  if (line.words && line.words.length > 0) return line.words;
  const tokens = (line.text || "").split(/\s+/).filter(Boolean);
  if (!tokens.length) return [];
  const start = line.time;
  const end = Math.max(start + 1.0, line.end || start + 3.5);
  const totalChars = tokens.reduce((acc, tok) => acc + Math.max(1, tok.length), 0);
  let cursor = start;
  return tokens.map((tok) => {
    const dur = ((end - start) * Math.max(1, tok.length)) / totalChars;
    const w = { start: cursor, end: cursor + dur, text: tok };
    cursor += dur;
    return w;
  });
}

function updateLrcDisplay(rawTime) {
  const currentTime = rawTime + state.lrcOffsetSec;
  const lines = state.lrcLines;
  const countdownEl = document.getElementById("lrcCountdown");
  const curEl = document.getElementById("lrcCurrent");
  if (!lines.length) {
    countdownEl.textContent = "";
    return;
  }

  let activeIdx = -1;
  for (let i = 0; i < lines.length; i++) {
    if (currentTime >= lines[i].time) activeIdx = i;
    else break;
  }

  const nextLine = activeIdx + 1 < lines.length ? lines[activeIdx + 1] : null;
  let waitSec = 0;
  if (activeIdx === -1 && lines[0]) {
    waitSec = lines[0].time - currentTime;
  } else if (activeIdx >= 0 && nextLine && currentTime > (lines[activeIdx].end || lines[activeIdx].time + 3) + 0.6) {
    waitSec = nextLine.time - currentTime;
  }

  if (waitSec > 0.1 && waitSec <= 4.0) {
    countdownEl.textContent = t("introIn", { n: Math.ceil(waitSec) });
  } else if (waitSec > 4.0) {
    countdownEl.textContent = t("breakLabel", { n: Math.ceil(waitSec) });
  } else {
    countdownEl.textContent = "";
  }

  if (state.activeLrcIdx !== activeIdx) {
    state.activeLrcIdx = activeIdx;
    document.getElementById("lrcPrev").textContent = activeIdx > 0 ? lines[activeIdx - 1].text : "";
    document.getElementById("lrcNext").textContent = activeIdx + 1 < lines.length ? lines[activeIdx + 1].text : "";
    curEl.innerHTML = "";

    if (activeIdx === -1) {
      const span = document.createElement("span");
      span.className = "lrc-word sung";
      span.textContent = t("introLabel");
      curEl.appendChild(span);
      return;
    }

    const words = buildLineWords(lines[activeIdx]);
    lines[activeIdx]._computedWords = words;
    words.forEach((w) => {
      const span = document.createElement("span");
      span.className = "lrc-word";
      span.textContent = w.text;
      curEl.appendChild(span);
    });
  }

  if (activeIdx >= 0) {
    const words = lines[activeIdx]._computedWords || [];
    const spans = curEl.querySelectorAll(".lrc-word");
    for (let i = 0; i < words.length && i < spans.length; i++) {
      const w = words[i];
      const sp = spans[i];
      if (currentTime >= w.end) {
        sp.style.setProperty("--fill", "100%");
        sp.classList.add("sung");
        sp.classList.remove("singing");
      } else if (currentTime >= w.start) {
        const pct = Math.min(100, Math.max(0, ((currentTime - w.start) / Math.max(0.08, w.end - w.start)) * 100));
        sp.style.setProperty("--fill", `${pct.toFixed(1)}%`);
        sp.classList.add("singing");
        sp.classList.remove("sung");
      } else {
        sp.style.setProperty("--fill", "0%");
        sp.classList.remove("singing", "sung");
      }
    }
  }
}

function startPlaybackLoop() {
  if (state.lrcRafId) cancelAnimationFrame(state.lrcRafId);
  function tick() {
    if (!audioInst.paused) {
      const curTime = audioInst.currentTime || 0;
      if (state.hasVocals && audioVocal.readyState >= 2 && !audioInst.seeking && !audioVocal.seeking) {
        const now = performance.now();
        if (audioVocal.paused && !audioVocal.ended) {
          audioVocal.currentTime = curTime;
          audioVocal.play().catch(() => {});
          state.lastVocalResyncAt = now;
        } else if (Math.abs(audioVocal.currentTime - curTime) > 0.06 && now - state.lastVocalResyncAt > 400) {
          audioVocal.currentTime = curTime;
          state.lastVocalResyncAt = now;
        }
      }
      updateLrcDisplay(curTime);
      state.lrcRafId = requestAnimationFrame(tick);
    }
  }
  state.lrcRafId = requestAnimationFrame(tick);
}

function setPlayButtonState(playing) {
  document.getElementById("icoPlay").classList.toggle("hidden", playing);
  document.getElementById("icoPause").classList.toggle("hidden", !playing);
  document.getElementById("lblPlayPause").textContent = playing ? t("btnPause") : t("btnSing");
}

function updatePlayerHeader() {
  if (!state.currentBundle) return;
  const tr = state.currentBundle.track;
  const modeLabel = tr.mode === "ai" ? t("modeAi") : t("modeFast");
  document.getElementById("playerTitle").textContent = tr.title;
  document.getElementById("playerSubtitle").textContent = `${tr.artist} • ${tr.genre} • ${modeLabel}`;
  document.getElementById("playerFormatHint").textContent = state.hasVocals
    ? t("formatDualStem")
    : t("formatInstOnly");
}

function resetPlayerUI() {
  document.getElementById("playerTitle").textContent = t("playerEmptyTitle");
  document.getElementById("playerSubtitle").textContent = t("playerEmptySub");
  document.getElementById("playerFormatHint").textContent = "";
  document.getElementById("lrcCountdown").textContent = "";
  document.getElementById("lrcPrev").textContent = "";
  document.getElementById("lrcCurrent").textContent = t("playerEmptyLyrics");
  document.getElementById("lrcNext").textContent = "";
  document.getElementById("timeDisplay").textContent = "00:00 / 00:00";
  document.getElementById("seekBar").value = "0";
  ["btnPlayPause", "btnStop", "seekBar", "btnEditLrc", "btnDownloadZip"].forEach((id) => {
    document.getElementById(id).disabled = true;
  });
  state.hasVocals = false;
  state.vocalLevel = 0;
  updateVocalGuideUI();
  setPlayButtonState(false);
}

function stopPlayback() {
  audioInst.pause();
  audioInst.currentTime = 0;
  if (state.hasVocals) {
    audioVocal.pause();
    audioVocal.currentTime = 0;
  }
  setPlayButtonState(false);
  updateLrcDisplay(0);
}

async function togglePlayPause() {
  if (!state.currentBundle) return;
  ensureAudioGraph();
  if (state.audioCtx.state === "suspended") await state.audioCtx.resume();

  if (audioInst.paused) {
    if (state.hasVocals) {
      audioVocal.currentTime = audioInst.currentTime;
    }
    try {
      await audioInst.play();
      if (state.hasVocals) {
        audioVocal.play().catch(() => {});
      }
      state.lastVocalResyncAt = performance.now();
      startPlaybackLoop();
      setPlayButtonState(true);
    } catch (err) {
      if (err && err.name === "AbortError") return;
      setPlayButtonState(false);
      showError(t("errPlaybackTitle"), err.message || t("errPlaybackMsg"));
    }
  } else {
    audioInst.pause();
    if (state.hasVocals) audioVocal.pause();
    setPlayButtonState(false);
  }
}

async function openTrackInPlayer(trackId) {
  const token = ++state.loadToken;
  try {
    stopPlayback();
    const bundle = await apiFetch(`/api/v1/tracks/${trackId}/bundle`);
    if (token !== state.loadToken) return;

    const fetches = [fetch(bundle.audio_url)];
    if (bundle.vocals_url) fetches.push(fetch(bundle.vocals_url));
    const responses = await Promise.all(fetches);
    if (token !== state.loadToken) return;

    if (!responses[0].ok) throw { status: responses[0].status, message: t("errAudioStream") };
    const instBlob = await responses[0].blob();
    let vocalBlob = null;
    if (bundle.vocals_url && responses[1] && responses[1].ok) {
      vocalBlob = await responses[1].blob();
    }
    if (token !== state.loadToken) return;

    state.currentBundle = bundle;
    state.lrcLines = bundle.lrc_lines || [];
    state.activeLrcIdx = -2;
    state.hasVocals = Boolean(vocalBlob);
    state.vocalLevel = 0;

    if (audioInst.src && audioInst.src.startsWith("blob:")) URL.revokeObjectURL(audioInst.src);
    audioInst.src = URL.createObjectURL(instBlob);
    audioInst.load();

    if (audioVocal.src && audioVocal.src.startsWith("blob:")) URL.revokeObjectURL(audioVocal.src);
    if (vocalBlob) {
      audioVocal.src = URL.createObjectURL(vocalBlob);
      audioVocal.load();
    } else {
      audioVocal.removeAttribute("src");
      audioVocal.load();
    }

    ["btnPlayPause", "btnStop", "seekBar", "btnEditLrc", "btnDownloadZip"].forEach((id) => {
      document.getElementById(id).disabled = false;
    });

    updatePlayerHeader();
    updateVocalGuideUI();
    applyGainLevels();
    updateLrcDisplay(0);
    setScreen("player");
  } catch (err) {
    if (token !== state.loadToken) return;
    showError(t("errOpenTrackTitle"), err.message || t("errOpenTrackMsg"));
  }
}

document.getElementById("btnPlayPause").addEventListener("click", togglePlayPause);
document.getElementById("btnStop").addEventListener("click", stopPlayback);

audioInst.addEventListener("timeupdate", () => {
  const dur = audioInst.duration || 0;
  const cur = audioInst.currentTime || 0;
  document.getElementById("timeDisplay").textContent = `${formatDuration(cur)} / ${formatDuration(dur)}`;
  if (dur > 0) document.getElementById("seekBar").value = String((cur / dur) * 100);
  updateLrcDisplay(cur);
});

audioInst.addEventListener("ended", () => {
  if (state.hasVocals) {
    audioVocal.pause();
    audioVocal.currentTime = 0;
  }
  setPlayButtonState(false);
});

document.getElementById("seekBar").addEventListener("input", (e) => {
  if (!audioInst.duration) return;
  const target = (Number(e.target.value) / 100) * audioInst.duration;
  audioInst.currentTime = target;
  if (state.hasVocals) audioVocal.currentTime = target;
  updateLrcDisplay(target);
});

document.getElementById("volumeBar").addEventListener("input", applyGainLevels);
document.getElementById("vocalGuideBar").addEventListener("input", (e) => setVocalLevel(e.target.value));
document.getElementById("btnVocalToggle").addEventListener("click", toggleVocalGuide);

function updateSyncLabel() {
  const sign = state.lrcOffsetSec >= 0 ? "+" : "";
  document.getElementById("syncOffsetLabel").textContent = `${sign}${state.lrcOffsetSec.toFixed(2)}${t("secUnit")}`;
}

document.getElementById("btnSyncMinus").addEventListener("click", () => {
  state.lrcOffsetSec = Math.max(-2.0, Math.round((state.lrcOffsetSec - 0.1) * 100) / 100);
  updateSyncLabel();
  updateLrcDisplay(audioInst.currentTime || 0);
});

document.getElementById("btnSyncPlus").addEventListener("click", () => {
  state.lrcOffsetSec = Math.min(2.0, Math.round((state.lrcOffsetSec + 0.1) * 100) / 100);
  updateSyncLabel();
  updateLrcDisplay(audioInst.currentTime || 0);
});

document.querySelectorAll("[data-stage-theme]").forEach((chip) => {
  chip.addEventListener("click", () => {
    document.querySelectorAll("[data-stage-theme]").forEach((c) => c.classList.remove("active"));
    chip.classList.add("active");
    document.getElementById("playerStage").className = `player-stage ${chip.dataset.stageTheme}`;
  });
});

document.getElementById("btnBackToCatalog").addEventListener("click", () => {
  audioInst.pause();
  if (state.hasVocals) audioVocal.pause();
  setPlayButtonState(false);
  setScreen("catalog");
});

document.getElementById("btnDownloadZip").addEventListener("click", async () => {
  if (!state.currentBundle) return;
  try {
    const res = await fetch(state.currentBundle.download_url);
    if (!res.ok) throw { message: t("errZipMsg") };
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `daary_track_${state.currentBundle.track.track_id}.zip`;
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } catch (err) {
    showError(t("errZipTitle"), err.message);
  }
});

document.getElementById("btnEditLrc").addEventListener("click", () => {
  if (!state.currentBundle) return;
  document.getElementById("lrcEditorArea").value = state.currentBundle.lrc_raw || "";
  document.getElementById("modal-lrc").classList.remove("hidden");
});

document.getElementById("btnSaveLrc").addEventListener("click", async () => {
  if (!state.currentBundle) return;
  const text = document.getElementById("lrcEditorArea").value;
  try {
    const res = await apiFetch(`/api/v1/tracks/${state.currentBundle.track.track_id}/lrc`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ lrc_text: text }),
    });
    state.currentBundle.lrc_raw = res.lrc_raw;
    state.lrcLines = res.lrc_lines || [];
    state.activeLrcIdx = -2;
    updateLrcDisplay(audioInst.currentTime || 0);
    document.getElementById("modal-lrc").classList.add("hidden");
  } catch (err) {
    showError(t("errSaveLrcTitle"), err.message);
  }
});

// Keyboard shortcuts on Player screen
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") {
    document.querySelectorAll(".modal-backdrop").forEach((m) => m.classList.add("hidden"));
    return;
  }
  const hasOpenModal = [...document.querySelectorAll(".modal-backdrop")].some((m) => !m.classList.contains("hidden"));
  if (hasOpenModal) return;

  const tag = (e.target && e.target.tagName) || "";
  if (["INPUT", "TEXTAREA", "SELECT"].includes(tag)) return;
  if (state.currentScreen !== "player" || !state.currentBundle) return;

  if (e.code === "Space") {
    e.preventDefault();
    togglePlayPause();
  } else if (e.code === "ArrowLeft" && audioInst.duration) {
    e.preventDefault();
    const target = Math.max(0, audioInst.currentTime - 5);
    audioInst.currentTime = target;
    if (state.hasVocals) audioVocal.currentTime = target;
    updateLrcDisplay(target);
  } else if (e.code === "ArrowRight" && audioInst.duration) {
    e.preventDefault();
    const target = Math.min(audioInst.duration, audioInst.currentTime + 5);
    audioInst.currentTime = target;
    if (state.hasVocals) audioVocal.currentTime = target;
    updateLrcDisplay(target);
  } else if (e.code === "KeyV") {
    e.preventDefault();
    toggleVocalGuide();
  }
});

// ---------- Screen 3: Upload & Drag-and-Drop ----------
const dropzone = document.getElementById("dropzone");
const upFileInput = document.getElementById("upFile");

function handleSelectedFile(file) {
  if (!file) return;
  dropzone.classList.add("has-file");
  const sizeMb = (file.size / (1024 * 1024)).toFixed(2);
  document.getElementById("dropzoneTitle").textContent = file.name;
  document.getElementById("dropzoneSub").textContent = t("dropzoneSelected", { size: sizeMb });

  const stem = file.name.replace(/\.[^.]+$/, "").trim();
  const titleEl = document.getElementById("upTitle");
  const artistEl = document.getElementById("upArtist");
  const parts = stem.split(/\s+[-–—]\s+/);
  if (parts.length >= 2) {
    if (!artistEl.value.trim()) artistEl.value = parts[0].trim();
    if (!titleEl.value.trim()) titleEl.value = parts.slice(1).join(" - ").trim();
  } else if (!titleEl.value.trim()) {
    titleEl.value = stem;
  }
}

function resetDropzoneUI() {
  dropzone.classList.remove("has-file", "drag-over");
  document.getElementById("dropzoneTitle").textContent = t("dropzoneTitle");
  document.getElementById("dropzoneSub").textContent = t("dropzoneSub");
}

upFileInput.addEventListener("change", () => {
  if (upFileInput.files.length) handleSelectedFile(upFileInput.files[0]);
});

["dragenter", "dragover"].forEach((evt) => {
  dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropzone.classList.add("drag-over");
  });
});

["dragleave", "drop"].forEach((evt) => {
  dropzone.addEventListener(evt, (e) => {
    e.preventDefault();
    dropzone.classList.remove("drag-over");
  });
});

dropzone.addEventListener("drop", (e) => {
  const files = e.dataTransfer && e.dataTransfer.files;
  if (files && files.length) {
    upFileInput.files = files;
    handleSelectedFile(files[0]);
  }
});

function stageLabel(stage) {
  const map = {
    queued: t("stageQueued"),
    parse: t("stageParse"),
    separate: t("stageSeparate"),
    lrc_gen: t("stageLrc"),
    done: t("stageDone"),
    failed: t("stageFailed"),
  };
  return map[stage] || stage;
}

document.getElementById("uploadForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  if (!upFileInput.files.length) {
    showError(t("errNoFileTitle"), t("errNoFileMsg"));
    return;
  }

  const fd = new FormData();
  fd.append("file", upFileInput.files[0]);
  fd.append("title", document.getElementById("upTitle").value.trim());
  fd.append("artist", document.getElementById("upArtist").value.trim());
  fd.append("genre", document.getElementById("upGenre").value.trim() || t("fallbackGenre"));
  fd.append("lyrics", document.getElementById("upLyrics").value);
  fd.append("mode", document.getElementById("upMode").value);
  fd.append("language", document.getElementById("upLang").value);
  fd.append("async_job", "true");

  const box = document.getElementById("dspProgressBox");
  const fill = document.getElementById("dspProgressFill");
  const text = document.getElementById("dspProgressText");
  const pct = document.getElementById("dspProgressPct");
  const btn = document.getElementById("btnStartDsp");

  box.classList.remove("hidden");
  btn.disabled = true;
  fill.style.width = "10%";
  pct.textContent = "10%";
  text.textContent = t("stageSending");

  try {
    const data = await apiFetch("/api/v1/karaoke/upload", {
      method: "POST",
      body: fd,
    });

    const { track_id, job_id } = data;
    if (state.activePollId) clearInterval(state.activePollId);

    state.activePollId = setInterval(async () => {
      try {
        const jData = await apiFetch(`/api/v1/karaoke/jobs/${job_id}`);
        const job = jData.job;
        const pVal = Math.max(10, Math.min(100, job.progress || 15));
        fill.style.width = `${pVal}%`;
        pct.textContent = `${pVal}%`;
        text.textContent = stageLabel(job.stage);

        if (job.stage === "done") {
          clearInterval(state.activePollId);
          state.activePollId = null;
          btn.disabled = false;
          document.getElementById("uploadForm").reset();
          document.getElementById("upGenre").value = t("defaultGenre");
          resetDropzoneUI();
          setTimeout(async () => {
            box.classList.add("hidden");
            await loadSystemStatus();
            await openTrackInPlayer(track_id);
          }, 350);
        } else if (job.stage === "failed") {
          clearInterval(state.activePollId);
          state.activePollId = null;
          btn.disabled = false;
          box.classList.add("hidden");
          showError(t("errProcessTitle"), job.error_msg || t("errProcessMsg"));
        }
      } catch (pollErr) {
        clearInterval(state.activePollId);
        state.activePollId = null;
        btn.disabled = false;
        box.classList.add("hidden");
        showError(t("errPollTitle"), pollErr.message || t("errPollMsg"));
      }
    }, 650);
  } catch (err) {
    btn.disabled = false;
    box.classList.add("hidden");
    showError(t("errUploadTitle"), err.message || t("errUploadMsg"));
  }
});

document.getElementById("btnCancelUpload").addEventListener("click", () => {
  if (state.activePollId) {
    clearInterval(state.activePollId);
    state.activePollId = null;
  }
  document.getElementById("btnStartDsp").disabled = false;
  document.getElementById("dspProgressBox").classList.add("hidden");
  document.getElementById("uploadForm").reset();
  document.getElementById("upGenre").value = t("defaultGenre");
  resetDropzoneUI();
  setScreen("catalog");
});

// ---------- Navigation, Language, Search & Modal Bindings ----------
document.querySelectorAll(".lang-btn").forEach((btn) => {
  btn.addEventListener("click", () => applyLanguage(btn.dataset.lang));
});

document.querySelectorAll(".nav-item").forEach((btn) => {
  btn.addEventListener("click", () => setScreen(btn.dataset.screen));
});

document.getElementById("btnGoUpload").addEventListener("click", () => setScreen("upload"));
document.getElementById("btnEmptyAdd").addEventListener("click", () => setScreen("upload"));
document.getElementById("btnResetSearch").addEventListener("click", () => {
  document.getElementById("searchQuery").value = "";
  document.getElementById("filterGenre").value = "__all__";
  loadCatalog();
});

document.querySelectorAll("[data-close]").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.getElementById(btn.dataset.close).classList.add("hidden");
  });
});

document.getElementById("btnErrorOk").addEventListener("click", () => {
  document.getElementById("modal-error").classList.add("hidden");
});

let searchDebounce = null;
document.getElementById("searchQuery").addEventListener("input", () => {
  clearTimeout(searchDebounce);
  searchDebounce = setTimeout(loadCatalog, 180);
});
document.getElementById("searchField").addEventListener("change", loadCatalog);
document.getElementById("filterGenre").addEventListener("change", loadCatalog);

// ---------- Init ----------
(async function init() {
  applyLanguage(state.lang);
  await loadSystemStatus();
})();

const countEl = document.querySelector("#count");
const hostEl = document.querySelector("#current-host");
const titleEl = document.querySelector("#current-title");
const saveBtn = document.querySelector("#save");
const statusEl = document.querySelector("#status");
const searchEl = document.querySelector("#search");
const listEl = document.querySelector("#list");
const emptyEl = document.querySelector("#empty");
const optionsLink = document.querySelector("#options");

let bookmarks = [];
let currentTab = null;

function pageCountLabel(count) {
  if (count === 0) {
    return "Nothing kept";
  }
  if (count === 1) {
    return "1 page kept";
  }
  return `${count} pages kept`;
}

function savedMatch() {
  if (!currentTab || !isSavableUrl(currentTab.url)) {
    return null;
  }
  return bookmarks.find((item) => item.url === currentTab.url) || null;
}

function formatSavedOn(timestamp) {
  try {
    return new Intl.DateTimeFormat(undefined, {
      day: "numeric",
      month: "short",
      year: "numeric",
    }).format(timestamp);
  } catch {
    return "";
  }
}

function setStatus(message, warn) {
  statusEl.textContent = message;
  statusEl.classList.toggle("warn", Boolean(warn));
}

function renderCurrent() {
  const url = currentTab && currentTab.url;
  if (!isSavableUrl(url)) {
    hostEl.textContent = "Not a web page";
    titleEl.textContent = "Only http and https pages can be kept.";
    saveBtn.disabled = true;
    saveBtn.textContent = "Can't keep this page";
    return;
  }

  hostEl.textContent = hostFromUrl(url);
  titleEl.textContent = cleanTitle(currentTab.title, url);
  const existing = savedMatch();
  saveBtn.disabled = false;
  saveBtn.textContent = existing ? "Update this page" : "Keep this page";
}

function renderList() {
  const shown = filterBookmarks(bookmarks, searchEl.value);
  listEl.replaceChildren();

  if (bookmarks.length === 0) {
    emptyEl.hidden = false;
    emptyEl.textContent =
      "Nothing kept yet. Open a page worth returning to, then keep it here.";
    return;
  }

  if (shown.length === 0) {
    emptyEl.hidden = false;
    emptyEl.textContent = "Nothing in the vault matches that search.";
    return;
  }

  emptyEl.hidden = true;
  const fragment = document.createDocumentFragment();
  for (const item of shown) {
    fragment.append(renderItem(item));
  }
  listEl.append(fragment);
}

function renderItem(item) {
  const li = document.createElement("li");
  li.className = "item";

  const text = document.createElement("div");
  text.className = "text";

  const host = document.createElement("div");
  host.className = "host";
  host.textContent = item.host || hostFromUrl(item.url);

  const name = document.createElement("div");
  name.className = "name";
  name.textContent = item.title;
  name.title = item.title;

  const meta = document.createElement("div");
  meta.className = "meta";
  const when = formatSavedOn(item.savedAt);
  meta.textContent = when ? `Saved ${when}` : "Saved";

  text.append(host, name, meta);

  const actions = document.createElement("div");
  actions.className = "actions";

  const open = document.createElement("button");
  open.type = "button";
  open.textContent = "Open";
  open.addEventListener("click", () => {
    openBookmark(item.url);
  });

  const remove = document.createElement("button");
  remove.type = "button";
  remove.textContent = "Delete";
  remove.setAttribute("aria-label", `Delete ${item.title}`);
  remove.addEventListener("click", async () => {
    try {
      bookmarks = await deleteBookmark(item.id);
      bookmarks.sort(byNewest);
      countEl.textContent = pageCountLabel(bookmarks.length);
      setStatus("Deleted.");
      renderCurrent();
      renderList();
    } catch (error) {
      console.error(error);
      setStatus("Couldn't delete that page.", true);
    }
  });

  actions.append(open, remove);
  li.append(text, actions);
  return li;
}

function byNewest(a, b) {
  return b.savedAt - a.savedAt;
}

async function refresh() {
  bookmarks = await readBookmarks();
  bookmarks.sort(byNewest);
  countEl.textContent = pageCountLabel(bookmarks.length);
  renderCurrent();
  renderList();
}

async function openBookmark(url) {
  if (!isSavableUrl(url)) {
    setStatus("That address can't be opened from the vault.", true);
    return;
  }
  await chrome.tabs.create({ url });
  window.close();
}

saveBtn.addEventListener("click", async () => {
  if (!currentTab || !isSavableUrl(currentTab.url)) {
    setStatus("That address can't be kept. Use an http or https link.", true);
    renderCurrent();
    return;
  }

  saveBtn.disabled = true;
  try {
    const result = await saveBookmark({
      title: currentTab.title,
      url: currentTab.url,
    });
    if (!result.ok) {
      setStatus("That address can't be kept. Use an http or https link.", true);
      return;
    }
    setStatus(result.updated ? "Updated." : "Kept.");
    await refresh();
  } catch (error) {
    console.error(error);
    setStatus("Couldn't save just now. Try again.", true);
  } finally {
    saveBtn.disabled = !isSavableUrl(currentTab && currentTab.url);
  }
});

searchEl.addEventListener("input", () => {
  renderList();
});

optionsLink.addEventListener("click", (event) => {
  event.preventDefault();
  chrome.runtime.openOptionsPage();
});

const GARDEN_FILE =
  "file:///Users/w26021198/Developer/Liminal_Layer/main%20site%20media/underoverwhelm2%202.html#garden";

document.querySelector("#garden").addEventListener("click", async () => {
  try {
    await chrome.tabs.create({ url: GARDEN_FILE });
  } catch (error) {
    console.error(error);
    setStatus("Chrome blocked the local garden. On chrome://extensions, open UnderOverWhelm and turn on Allow access to file URLs.", true);
  }
});

chrome.storage.onChanged.addListener((changes, area) => {
  if (area !== "local" || !Object.prototype.hasOwnProperty.call(changes, VAULT_STORAGE_KEY)) {
    return;
  }
  refresh().catch((error) => {
    console.error(error);
    setStatus("Couldn't read the vault.", true);
  });
});

async function init() {
  try {
    const tabs = await chrome.tabs.query({ active: true, currentWindow: true });
    currentTab = tabs[0] || null;
  } catch (error) {
    console.error(error);
    currentTab = null;
  }
  try {
    await refresh();
  } catch (error) {
    console.error(error);
    countEl.textContent = "Couldn't read the vault";
    setStatus("Storage for this browser profile didn't respond.", true);
  }
}

init();

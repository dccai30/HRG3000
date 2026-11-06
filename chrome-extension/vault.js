/* Shared storage helpers for the popup, options page, and service worker. */

const VAULT_STORAGE_KEY = "bookmarks";
const MAX_URL_LENGTH = 65536;
const MAX_TITLE_LENGTH = 300;

function isSavableUrl(url) {
  if (typeof url !== "string" || url.length === 0 || url.length > MAX_URL_LENGTH) {
    return false;
  }
  try {
    const parsed = new URL(url);
    return parsed.protocol === "http:" || parsed.protocol === "https:";
  } catch {
    return false;
  }
}

function hostFromUrl(url) {
  try {
    return new URL(url).host;
  } catch {
    return "";
  }
}

function cleanTitle(title, url) {
  const host = hostFromUrl(url);
  const raw = typeof title === "string" ? title.replace(/\s+/g, " ").trim() : "";
  if (!raw || raw === url) {
    return host || url;
  }
  return raw.slice(0, MAX_TITLE_LENGTH);
}

async function readBookmarks() {
  const stored = await chrome.storage.local.get(VAULT_STORAGE_KEY);
  const list = stored[VAULT_STORAGE_KEY];
  if (!Array.isArray(list)) {
    return [];
  }
  return list.filter(
    (item) =>
      item &&
      typeof item.id === "string" &&
      typeof item.url === "string" &&
      typeof item.title === "string" &&
      isSavableUrl(item.url)
  );
}

async function writeBookmarks(bookmarks) {
  await chrome.storage.local.set({ [VAULT_STORAGE_KEY]: bookmarks });
}

async function saveBookmark({ title, url }) {
  if (!isSavableUrl(url)) {
    const existing = await readBookmarks();
    return { ok: false, reason: "not-http", count: existing.length };
  }

  const bookmarks = await readBookmarks();
  const previous = bookmarks.find((item) => item.url === url);
  const entry = {
    id: previous ? previous.id : crypto.randomUUID(),
    title: cleanTitle(title, url),
    url,
    host: hostFromUrl(url),
    savedAt: Date.now(),
  };
  const next = [entry, ...bookmarks.filter((item) => item.url !== url)];
  await writeBookmarks(next);
  return {
    ok: true,
    updated: Boolean(previous),
    bookmark: entry,
    count: next.length,
  };
}

async function deleteBookmark(id) {
  const bookmarks = await readBookmarks();
  const next = bookmarks.filter((item) => item.id !== id);
  await writeBookmarks(next);
  return next;
}

function filterBookmarks(bookmarks, query) {
  const needle = String(query || "").trim().toLowerCase();
  if (!needle) {
    return bookmarks.slice();
  }
  return bookmarks.filter((item) => {
    const haystack = `${item.title} ${item.host} ${item.url}`.toLowerCase();
    return haystack.includes(needle);
  });
}

importScripts("vault.js");

const MENU_ID = "save-page-to-vault";

async function installContextMenu() {
  await chrome.contextMenus.removeAll();
  await chrome.contextMenus.create({
    id: MENU_ID,
    title: "Save page to vault",
    contexts: ["page"],
    documentUrlPatterns: ["http://*/*", "https://*/*"],
  });
}

chrome.runtime.onInstalled.addListener(() => {
  installContextMenu().catch((error) => {
    console.error("Bookmark Vault could not install its menu.", error);
  });
});

chrome.contextMenus.onClicked.addListener((info, tab) => {
  if (info.menuItemId !== MENU_ID) {
    return;
  }
  const url = info.pageUrl || (tab && tab.url);
  const title = tab && tab.title;
  rememberPage(url, title);
});

chrome.commands.onCommand.addListener((command) => {
  if (command !== "save-current-page") {
    return;
  }
  rememberActiveTab();
});

async function rememberActiveTab() {
  const tabs = await chrome.tabs.query({ active: true, lastFocusedWindow: true });
  const tab = tabs[0];
  if (!tab) {
    await showBadge("!");
    return;
  }
  await rememberPage(tab.url, tab.title);
}

async function rememberPage(url, title) {
  try {
    const result = await saveBookmark({ url, title });
    await showBadge(result.ok ? "OK" : "!");
  } catch (error) {
    console.error("Bookmark Vault could not save this page.", error);
    await showBadge("!");
  }
}

async function showBadge(text) {
  const color = text === "OK" ? "#243028" : "#7a3e2e";
  try {
    await chrome.action.setBadgeBackgroundColor({ color });
    if (chrome.action.setBadgeTextColor) {
      await chrome.action.setBadgeTextColor({ color: "#f3efe6" });
    }
    await chrome.action.setBadgeText({ text });
  } catch (error) {
    console.error(error);
  }
  setTimeout(() => {
    chrome.action.setBadgeText({ text: "" }).catch(() => {});
  }, 1600);
}

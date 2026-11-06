# Bookmark Vault

A Chrome extension for pages you want to come back to. It stores the title, address, and site of each page in `chrome.storage.local`. There is no account, no server, and no sync. The list lives only in the browser profile where you installed it.

You can keep the current tab, search what you have saved, open a page, and delete one. The popup says how many pages are kept. The options page repeats that count in a full tab.

Only `http` and `https` addresses are accepted. Chrome pages, the new tab page, and other internal addresses are declined.

## Load it in Chrome

1. Open Chrome and go to `chrome://extensions`.
2. Turn on **Developer mode** (the switch at the top right).
3. Click **Load unpacked**.
4. Select the `chrome-extension` folder (the folder that contains this file and `manifest.json`, not a parent folder).

Pin **Bookmark Vault** from the puzzle-piece menu if the toolbar icon is hidden.

## Keep a page

- Click the toolbar icon and choose **Keep this page**. The popup shows the page title and host.
- Right-click a web page and choose **Save page to vault**.
- Press **Alt+Shift+V** to save the current page without opening the popup. If Chrome does not reserve that shortcut, set one at `chrome://extensions/shortcuts`. The command is named “Save the current page to the vault”.

Saving the same address again updates its title and moves it to the top. A short **OK** on the icon means the page was kept. **!** means the address was not an http(s) link, or the save failed.

## Where the data lives

Bookmarks are stored only in this browser profile, inside the extension’s local storage. They are not uploaded. Removing the extension, or clearing extension data for this profile, deletes the vault.

const countEl = document.querySelector("#count");
const ledeEl = document.querySelector("#lede");

function describe(count) {
  if (count === 0) {
    return { heading: "Nothing kept yet", lede: "The vault in this browser profile is empty." };
  }
  if (count === 1) {
    return { heading: "1 page", lede: "One page is kept in this browser profile." };
  }
  return {
    heading: `${count} pages`,
    lede: `${count} pages are kept in this browser profile.`,
  };
}

async function showCount() {
  const bookmarks = await readBookmarks();
  const copy = describe(bookmarks.length);
  countEl.textContent = copy.heading;
  ledeEl.textContent = copy.lede;
}

showCount().catch((error) => {
  console.error(error);
  countEl.textContent = "Couldn't read the vault";
  ledeEl.textContent = "Storage for this browser profile didn't respond.";
});

chrome.storage.onChanged.addListener((changes, area) => {
  if (area === "local" && Object.prototype.hasOwnProperty.call(changes, VAULT_STORAGE_KEY)) {
    showCount().catch((error) => {
      console.error(error);
    });
  }
});

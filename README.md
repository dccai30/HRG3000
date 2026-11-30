# Liminal Layer

## Liminal garden

A browser garden that represents pages you choose to keep. The Chrome extension, UnderOverWhelm, stores a page’s title and address in that browser only. There is no account and no upload. A garden button opens a local lawn page.

**chrome-extension** is that vault. Load the folder unpacked in Chrome. The garden button opens the local `garden_demo.html` on your machine.

**garden-alt** is a separate prototype. Sample pages are already tagged with themes. Each theme grows one plant, and a week slider changes how large each plant is. Clicking a plant lists the pages that grew it. It does not read the vault or anyone’s social account.

```bash
cd garden-alt
npm install
npm run dev
```

The alt garden listens on port 4321.

## Hyper Resonant Garden 3000

`hyper-resonant-garden-3000` reads an Instagram data download and turns engagement into named interests. It counts what you saved, then what you shared or reposted, then what you liked. It ignores Meta’s own topic labels, ads categories, DMs, and media files. From that weighted summary it asks a model, or an offline fallback, to name distinct interests, attach evidence, and give each one a plant. You can also export a packet and drop it into Claude instead of calling an API.

```bash
cd hyper-resonant-garden-3000
pip install -e ".[dev]"
python -m hrg3000 samples/mini_export --heuristic --summary-only
```

Real Instagram downloads stay out of the repo. `samples/mini_export` is synthetic.

# Marcelo Angriman: sitio estático (fuera de Wix)

Plain HTML/CSS/JS. No build step, no framework, no monthly fee.

```
index.html            all pages (Inicio, Curriculum, Libros, Columnas…, Contacto) as #sections
data/columnas.json    every column: { titulo, url, fecha, anio }  ← newest first
data/libros.json      every book: { titulo, detalle, tapa }
img/                  portrait + book covers
.pages.yml            config for Pages CMS (optional point-and-click editor)
```

## Add a new column (30 seconds)

Open `data/columnas.json` and paste a new entry **at the top**:

```json
 {
  "titulo": "Título de la nueva columna",
  "url": "https://www.rionegro.com.ar/opinion/...",
  "fecha": "2026-12-20",
  "anio": "2026"
 },
```

The home page's "Últimas columnas" and the year pages update by themselves.
On GitHub you can do this straight in the browser (pencil icon → edit → Commit), and the site redeploys within a minute.
With Pages CMS (https://app.pagescms.org, log in with GitHub) you get a form instead of JSON.

The "Columnas 2026" page shows every entry whose year matches `ACTUAL` in `index.html`; the "Archivo" page shows all the other years, with a search box and year filters. When 2027 starts, change `ACTUAL` to `2027` and the nav label to "Columnas 2027".

## Publish for free

1. Create a GitHub account and a repository (e.g. `marceloangriman`), upload this folder's contents.
2. Settings → Pages → Deploy from branch `main` / root. Site appears at `https://<user>.github.io/marceloangriman/`.
   (Cloudflare Pages or Netlify work the same way: connect the repo, no build command, output folder `/`.)
3. Optional custom domain: register `marceloangriman.com.ar` at nic.ar (about ARS 8.500/year in Nov 2026, needs CUIT/CUIL + Clave Fiscal nivel 2), then point it at GitHub Pages in Settings → Pages → Custom domain.

## Contact form

The form posts to Web3Forms (free tier). Get an access key at https://web3forms.com with Marcelo's email, then add it to the form tag in `index.html`:

## Still to carry over from Wix

- Photos on the Participaciones page (~35 images) and the 6 newspaper clippings on the old Columnas page.
- The PDF "Twitch, música y pseudodeporte" is hosted on Wix (filesusr.com): download it into `docs/` and update its link before closing the Wix site.
- The header library photo on Wix is a Wix stock image (licensed only for Wix sites), so the new header is drawn in code instead.

## Add a column automatically

Open a new Issue at https://github.com/Whosfd/MarceloAngriman/issues/new and paste the rionegro.com.ar link (or several) in the title. The "Agregar columna" workflow reads the title and publication date, adds it to `data/columnas.json`, commits, and closes the issue. Only the repository owner can trigger it. You can also run it from Actions > Agregar columna > Run workflow.

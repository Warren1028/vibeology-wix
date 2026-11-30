# VIBEology Medspa website (Wix)

Readable source for the service pages, the content for the Wix CMS, and the original files we were given.

## Folders
| Folder | What it is |
|---|---|
| `src/neurotoxin/index.html` | The Neurotoxin page. Plain HTML with a comment above every section. Edit text here. |
| `src/fillers/index.html` | The Dermal Fillers page, same layout. |
| `src/shared/styles.css` | Colors, fonts and layout for all pages. Brand colors are at the top. |
| `assets/` | Photos (hero, provider). |
| `tools/build.py` | Packs a page into ONE file for Wix. |
| `dist/` | The built files (`neurotoxin-main.html`, `dermal-fillers.html`). **These are what you paste into Wix.** |
| `cms-csv/` | One row per service page (title, slug, SEO title, meta, body) for the Wix CMS. |
| `source-files/design-pdfs/` | The 7 desktop design PDFs from the client. |
| `source-files/copy/` | The copy workbook and the Word copy drafts. |

## Edit and rebuild
1. Change text in `src/neurotoxin/index.html` or styles in `src/shared/styles.css`.
2. Run `python3 tools/build.py neurotoxin` or `python3 tools/build.py fillers` (needs `pip install pillow`).
3. Paste the new file from `dist/` into Wix.

## Put a page in Wix
1. Create a blank page. Add **Embed Code > HTML** and choose **Code**.
2. Paste the whole contents of the file from `dist/`.
3. Set the embed to full width and set the height:
   - Neurotoxin: about **5,600 px** desktop, **9,500 px** mobile
   - Dermal Fillers: about **5,600 px** desktop, **9,700 px** mobile

## Status
- Done: Neurotoxin main page and Dermal Fillers main page (from their design PDFs).
- Not built yet: the individual area pages, Skin Rejuvenation, Wellness, Home, Savings, About.
- **No consultation or inquiry form yet.** Button destinations and forms still need to be agreed with Ralph and the client. The "Book a Consultation" buttons currently go to the Jane booking page.

## Key facts
- Booking link used on the buttons: https://vibeology.janeapp.com (opens in a new tab)
- Phone 972-533-6293 · 4580 W University Dr #132, Prosper, TX 75078
- Botox $12/unit, Dysport $4/unit, Letybo $7/unit (confirm before publishing)
- Embedded code shows inside a frame, so Google reads it poorly. Native Wix text is better for SEO.
- Nothing is published until the owner approves design, content and dosing wording.

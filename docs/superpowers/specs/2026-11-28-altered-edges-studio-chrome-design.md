# Altered Edges pages: studio chrome

Rebuild every HTML page on the Altered Edges public site so it uses the Casual Technologies frame. Readable copy stays word for word. File paths stay where Apple and Google already point.

## Outcome

A person who leaves casualtechnologies.dev for a game, a privacy policy, support, or account deletion lands on a page with the same header, type, borders, and shadows as the company site. The masthead and main buttons use that app’s accent. The sentences, emails, store links, and image alt text already on the page are unchanged.

## Pages

All 23 HTML files. Paths do not move, and no page is deleted.

| Accent | Pages |
| --- | --- |
| Word Slug gold `#E7A351` | `index.html`, `support.html`, `privacy-policy.html`, `privacy_policy.html`, `original-word-sluggers.html`, `ws/index.html`, `ws/support.html`, `ws/privacy-policy.html`, `ws/original-word-sluggers.html`, `ws/invite.html`, `ws/word-slug-2-account-deletion.html` |
| Thump amber `#FFB020` | `thump/index.html`, `thump/support.html`, `thump/privacy-policy.html` |
| MemSmith gold `#F5C542` | `memsmith/index.html`, `memsmith/support.html`, `memsmith/privacy-policy.html` |
| Gym Bingo orange `#FF8811` | `gb/index.html`, `gb/support.html`, `gb/privacy-policy.html` |
| Pocket Judge indigo `#4F46E5` | `pj/index.html`, `pj/support.html`, `pj/privacy-policy.html` |

Word Slug gold is the accent already compiled into the shared Freelancer stylesheet (`rgb(231, 163, 81)`). The other apps currently wear that gold too. This pass gives them the accent from their own app.

## Frame

Shared rules live in a new `css/studio.css`. Pages stop linking `css/styles.css`, Font Awesome, Montserrat, and Lato. `css/styles.css` and `js/scripts.js` stay in the repo unused. Bootstrap’s navbar script is not required.

- Header: cream bar, 3px petrol border, the round Casual Technologies flamingo, the words “Casual Tech,” and a link to `https://casualtechnologies.dev/`. The flamingo file is copied from the company site into `assets/img/casual-tech-icon.jpg`. Nested pages use the correct relative path.
- Type: Oswald for headings, Plus Jakarta Sans for body. Both load from Google Fonts, with a sans-serif fallback so the copy is still readable if the font request fails.
- Color: page background mint `#78C9B6`, ink petrol `#1F3C40`, cards cream `#F7F3DF`. The app accent is a custom property set by a class on `<body>` (`theme-word-slug`, `theme-thump`, `theme-memsmith`, `theme-gym-bingo`, `theme-pocket-judge`). It colors the masthead band and the main buttons only.
- Shape: 3px petrol borders and a hard offset shadow, matching the company site. No Freelancer star dividers.
- Footer: the copyright line and footer links already on that page, in the petrol bar. The flamingo may sit beside that line. The footer adds no new words. “Casual Tech” appears only in the header link, which the text check ignores.

Each page keeps the navigation links it already has, with the same visible label and the same `href`. The “Menu” toggle label does not have to survive. A simple button may replace it for small screens.

## Page kinds

**Game and marketing homes** (`index.html` files, both original-word-sluggers pages). Keep the existing logos, app icons, screenshots, store-badge images, headings, and paragraphs. Store `href`s and `alt` text stay. The hero sits on the app accent.

**Privacy, support, and account deletion.** Every heading and paragraph stays in the same order, inside a cream card. Nothing is summarized or reordered.

**Invite** (`ws/invite.html`). The inline script is copied unchanged. The elements it uses keep `id="status"` and `id="open-app"`. Open Graph and Twitter tags stay, including the absolute image and page URLs. Static sentences stay, including “A friend challenged you to a match.”, “Play now”, and “Don’t have the app?” with that apostrophe.

## Text lock

Before editing, snapshot every HTML file. After the rebuild, the snapshot must match. A page is not done while its diff shows a missing, reordered, or reworded string. Equality is on the whole remaining text, not “the old words still appear somewhere.”

Parse the old file and the new file, then:

1. Record the invite page’s inline script text first. Then drop `script`, `style`, and `link` from both. Drop the nav button whose visible text is “Menu” from both.
2. Drop from the new file only the header link whose `href` is `https://casualtechnologies.dev/`, and any image whose `src` ends in `casual-tech-icon.jpg`.
3. Compare `<title>` and `<meta name="description">` exactly.
4. On `ws/invite.html` only, compare every `og:` and `twitter:` meta `content` exactly, and compare the recorded inline script text exactly.
5. Compare the whitespace-collapsed `textContent` of `body`. Rendered text is what counts, so `&copy;` and `©` are the same character.
6. Compare `a[href]` values in document order, including `mailto:` addresses and query strings.
7. Compare `img[src]` and `img[alt]` in document order, including empty and `...` alt text.

Not allowed:

- Changing `alterededges@gmail.com` to any other address.
- Replacing “Altered Edges” inside a sentence, a title, or a meta description.
- Editing the invite script, or renaming `status` and `open-app`.
- Dropping a duplicate file because another copy exists.

## Check

A script in the public repo runs the comparison above and prints a per-file diff. The pass condition is an empty diff on all 23 files. Re-run that script before the work is called done.

## Out of scope

Rewriting marketing or legal sentences. Changing support mail. Adding games to casualtechnologies.dev. Removing duplicate HTML files. Restyling the company site again. Deleting `css/styles.css` or `js/scripts.js`.

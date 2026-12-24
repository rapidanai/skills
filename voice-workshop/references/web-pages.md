# Web pages and previews

## Read the source

For a local build, read the source file rather than extracting the rendered URL. Source preserves exact copy, emphasis spans, and heading order. Use the browser to confirm the rendering. If before/after mockups repeat headings, list only top-level sections and chapter labels. Strip the nested mock markup and show each section once.

## Edit, rebuild, verify

1. Find the component by searching for a distinctive phrase. Edit the source (e.g. `src/pages/*.jsx` and its sibling `.css`), never generated `dist/**/*.html`. That output is replaced by the next build.
2. Build, check the exit code, then run the separate prerender step on Vite-style sites. A failed build can leave old `dist` content for prerender to reuse. If the terminal mistakes a bare `vite build` for a server, capture a log: `npx vite build > /tmp/vb.log 2>&1; echo "EXIT=$?"; tail -20 /tmp/vb.log`.
3. Search the generated HTML for the new phrase (`grep -o '<new phrase>' dist/<route>.html`), then screenshot the served section. For single-line minified HTML, verify the changed string with a targeted search instead of reading the full-file diff.

A terminology change covers headings, body, mock captions, alt text, and slider labels. Search for the old term, rebuild, and verify. For a repeated cliché, flag each instance and let the user decide; do not rewrite the rest of the page automatically.

## Rejected visual labels

A rejected chip, badge, or tag calls for a component and CSS decision. Ask what it conveys. Record the visual preference under Patterns with a before/after. Find other uses and ask which should change; a structural state label may still be needed.

- **The copy already conveys it:** Remove the label at the requested location (for example, an eyebrow number that repeats the section order). For a shared component, make the prop optional (`{n && <span ...>}`) and drop it at that call site only. Count matches in each prerendered page (`grep -o 'class-token' dist/<route>.html | wc -l`). Report the siblings that retain it; let the user decide whether to change the set.
- **The label carries an idea absent from the copy:** Use a small, low-opacity line-art watermark behind the text, bleeding past the block’s corner. Keep stroke, viewBox, opacity, and corner consistent across icons. Pick the icon for the caption’s subject, not the label text: a stopwatch for a decision window, a clipboard for a solved chore, or a camera for photographs.

For a watermark, put an inline SVG inside the text block. Give the block `position:relative` and `overflow:hidden`; make the SVG `position:absolute` with negative `right`/`bottom` and roughly 8–13% ink. Keep the copy above it with `position:relative;z-index:1`. Gate shared-component styles on the mark (`mark ? ' cb-cap--mark' : ''`) so labels still work elsewhere. Verify the computed style and bounding box in the browser.

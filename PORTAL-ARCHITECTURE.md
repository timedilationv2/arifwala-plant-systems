# Unified documentation portal

`index.html` is the only application entry point. `portal.js` owns the hash routes,
mode navigation, page positions, query state, source comparison, and history.
`portal.css` is the single design system. The page switches views in the same DOM;
it does not load separate HTML applications or iframe readers.

`build-portal.py` compiles the existing Markdown rendering, proposal images,
editorial guide, drawing register, water-system records and cooling review into
one static shell. The original Markdown and PDF files remain independent source
assets. PDF preview images are generated deterministically from the existing PDF
files by `render-report-pages.py`. `legacy-route.js` routes earlier shared URLs
into the unified workspace. No server or external dependency is required to read it.

Routes include `#docs/page-13`, `#source/page-13`, `#report/full/page-10`,
`#summary/page-1`, `#drawings/page-169`, `#index?q=DFZ156A-S-01`, and
`#water/overview?q=370%20m3%2Fh`. The source page number is shared between the
Markdown and original views; authored PDF page numbers are tracked separately.
Source citations open a comparison panel without replacing the active route.

The five-page portal user guide shares the report reader at `#report/userguide/page-1`. Its PDF and rendered pages are in the same document workspace; the main PDF report tab returns to the expanded reference guide.

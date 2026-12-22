# Navigation study

- [Material for MkDocs navigation](https://github.com/squidfunk/mkdocs-material/blob/master/docs/setup/setting-up-navigation.md): section hierarchy, current anchors and tracking. We applied a structured collapsible contents rail and scroll tracking with stable hashes.
- [Docusaurus sidebar items](https://docusaurus.io/docs/sidebar/items): category-grouped links. We group source ranges by proposal and annex instead of listing 178 unrelated links.
- [Google Chrome scrollspy guidance](https://github.com/GoogleChrome/modern-web-guidance/blob/main/skills/modern-web-guidance/guides/ui-components/scrollspy.md): synchronize active navigation with visible content and expose the active state semantically. This implementation uses requestAnimationFrame and aria-current for older-browser compatibility.
- [GitHub documentation style guide](https://docs.github.com/en/contributing/style-guide-and-content-model/style-guide): short, descriptive navigation labels derived from content.

This is a standalone implementation inspired by those patterns, not a fork of any of those projects. The Markdown remains the content source.

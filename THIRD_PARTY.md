# Third-party components

The deployed browser build uses the following upstream projects. This list is informational, not a substitute for their license texts. The public source snapshot intentionally excludes generated third-party browser distributions because the supplied release export lacks its full dependency/license inventory.

| Component | Role | Project |
| --- | --- | --- |
| MathLive | Structural math field and preview | https://github.com/arnog/mathlive |
| Tiptap / ProseMirror | Rich text editor | https://github.com/ueberdosis/tiptap / https://prosemirror.net/ |
| CodeMirror | Optional LaTeX code editor | https://codemirror.net/ |
| Fuse.js | Symbol search | https://www.fusejs.io/ |
| Floating UI | Positioning utilities | https://floating-ui.com/ |
| DOMPurify | Sanitization | https://github.com/cure53/DOMPurify |
| Lucide | Interface icons | https://lucide.dev/ |
| Vazirmatn | Persian and Latin typography | https://github.com/rastikerdar/vazirmatn |
| KaTeX fonts | Mathematical typography | https://github.com/KaTeX/KaTeX |
| esbuild | Historic bundling tool | https://esbuild.github.io/ |

Telegram's Mini App bridge is loaded from Telegram's official script endpoint at runtime.

The historical build recipe also used transitive dependencies. Before redistributing any generated bundles or fonts, obtain the exact dependency lockfile, upstream license texts, copyright notices and any required source or attribution from the original verified build environment.

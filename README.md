# deviablo.github.io

Source of <https://deviablo.github.io>, in English and German.

| Path | What it is |
| --- | --- |
| `projects.json` | The projects in the order of the start page, with their texts |
| `myworkspace.json` | The texts of My Workspace, which has a page with sections of its own |
| `assets/` | Icons and screenshots |
| `hero.svg`, `style.css` | The picture on the start page and the styles of all pages |
| `build.py` | Builds the pages, needs only Python 3.9 or later |
| `docs/` | The finished website, served by GitHub Pages. Never edit it by hand, every build replaces it |

## Build

```sh
python3 build.py                             # build docs/
python3 build.py --all                       # build preview/, also with projects that are not public yet
python3 -m http.server 8000 -d preview       # look at it on http://localhost:8000
```

## Change something

- **New release of an app:** raise `"version"` in `projects.json` and build again. The download links follow from it.
- **New project:** `"public": true` shows it, `"released": true` adds the download buttons.
- **Page with sections of its own:** set `"web": true` and name the file with the texts in `"file"`. `block()` in `build.py` knows the kinds of blocks. In that file, `{"soon": …, "released": …}` holds two texts: the first is shown until `"released"` is true.
- **Screenshots:** width and height are next to the file name. `myftp-server.de.png` replaces `myftp-server.png` on the German pages and needs the same size.

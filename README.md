# deviablo.github.io

Source of <https://deviablo.github.io>, in English and German.

- `projects.json`: the projects and all their texts
- `hero.svg`: the picture on the start page
- `build.py`: builds the pages, needs only Python 3.9 or later
- `docs/`: the finished website, served by GitHub Pages

```sh
python3 build.py                             # build docs/
python3 build.py --all                       # build preview/, also with projects that are not public yet
python3 -m http.server 8000 -d preview       # look at it on http://localhost:8000
```

In `projects.json`, `"public": true` shows a project, `"released": true` adds the download buttons. After a new release, raise `"version"` and build again.

A screenshot such as `assets/myftp-server.de.png` replaces `myftp-server.png` on the German pages.

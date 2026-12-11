# Neo-Swiss Delivery qBittorrent Theme

![Delivery Dark. Swiss typography, chartreuse asterisk and a segmented transfer bar on graphite.](docs/delivery-dark.png)

**Delivery Dark** brings The Delivery Agency’s Neo-Swiss palette to the qBittorrent desktop app. Graphite surfaces, hairline rules, and chartreuse accents give active transfers a clear place in the grid.

[**Download delivery-dark.qbtheme**](https://github.com/maisoncastro/Neo-Swiss-Delivery-qBittorrent-theme/releases/latest/download/delivery-dark.qbtheme) · [Installation](#installation) · [Build from source](#build-from-source)

![Delivery Dark transfer view with status tiles, a chartreuse selection underline, a progress bar and sample transfers.](docs/transfers.png)

<sub>Theme preview rendered in Qt with sample transfers.</sub>

## Installation

1. Download [**delivery-dark.qbtheme**](https://github.com/maisoncastro/Neo-Swiss-Delivery-qBittorrent-theme/releases/latest/download/delivery-dark.qbtheme) and save it where you keep your themes.
2. Open **Tools → Options → Behavior → Interface** in qBittorrent. Enable **Use custom UI Theme** and select the file.
3. Exit and reopen qBittorrent.

Tested with **qBittorrent 5.3.1 on Windows 11**. The theme uses the same dark palette in both system color modes. [qBittorrent’s custom theme guide](https://github.com/qbittorrent/qBittorrent/wiki/How-to-use-custom-UI-themes)

## Design

| Color | Role |
| --- | --- |
| `#1C1C1B` Graphite | Main canvas |
| `#232323` Charcoal | Menus and raised surfaces |
| `#F7F7F5` Paper | Primary text |
| `#D6FA52` Chartreuse | Focus, active states, and selected tabs |

Square status tiles distinguish active, idle, and errored transfers. The font stack favors **Hanken Grotesk** for the interface and **Fragment Mono** for numeric detail, with local fallbacks.

<details>
<summary><strong>Options preview</strong></summary>

![Delivery Dark speed settings with square controls and chartreuse focus accents.](docs/options.png)

</details>

## Build from source

The stylesheet, palette, and SVG assets are in `src-swiss/`. Compile the checked-in resources with Python and Qt’s resource compiler.

```sh
python -m pip install PySide6-Essentials
python build_swiss.py --bundle-only
```

The bundle is written to `dist/delivery-dark.qbtheme`. To render the sample views locally, run `python preview.py`.

## Credits

Design language by [The Delivery Agency](https://thedelivery.agency/). Icons adapted from [Lucide](https://lucide.dev/) and [Feather](https://feathericons.com/). [Third-party license notices](THIRD-PARTY-LICENSES.txt)

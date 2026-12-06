# Simple Earth Systems

Browser-based Earth system model labs for an introductory Earth History class. Every lab is a single self-contained HTML page that runs in the browser, with nothing to install.

**Live site:** https://thefallingduck.github.io/simple-earth-systems/

## Labs

| Folder | Lab | Topic |
| --- | --- | --- |
| `thermostat/` | Weathering Thermostat | Silicate weathering as a long-term climate feedback |
| `continents/` | Continents and Sunlight | Continental position, albedo and heat transport |
| `sensitivity/` | Climate Sensitivity Lab | CO₂ doubling and climate feedbacks |
| `ocean-carbon/` | Ocean Carbon and Acid | Ocean carbonate chemistry and acidification |
| `petm/` | PETM Carbon Pulse | Explorer for cGENIE runs of the Paleocene–Eocene Thermal Maximum |
| `burial-oxygen/` | Burial and Oxygen | Organic carbon burial and atmospheric oxygen |
| `plants/` | Greening the Continents | Land plants, weathering and Paleozoic CO₂ drawdown |

## PETM data and scripts

`petm/petm-explorer.html` loads `petm/petm-runs.json`, which holds output from a set of [cGENIE](https://github.com/derpycode/cgenie.muffin) runs on an early Eocene configuration. `petm/make_exp.sh` sets up the experiments and `petm/extract.py` pulls the time series into the JSON file. `cgenie/run-cgenie-test.sh` is a smoke test for building and running cGENIE.

Because the explorer fetches a JSON file, open it through a web server (GitHub Pages, or `python3 -m http.server` locally) rather than straight from disk.

## License

No license has been chosen yet.

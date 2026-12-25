## What changed

## How tested
- [ ] `bash -n scripts/launch.sh` and `python -m json.tool manifest.json`
- [ ] `python -m py_compile src/omarchy_classic_games/*.py src/omarchy_classic_games/games/*.py tests/*.py`
- [ ] `PYTHONPATH=src python -m unittest discover -s tests -v`
- [ ] `PYTHONPATH=src python -m omarchy_classic_games.launcher --demo` and `--selftest`

# Contrib

This folder holds one-off scripts for reproducing or inspecting a result on request. They are not part of the documented surface: the build, `tools/check.py` and CI do not run them, and `DEVELOPING.md` does not describe them.

| Script                  | What it does                                                                                                                                                     |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `vedyakshara_census.py` | Counts the consonant pairs of the Vedyari note. Run it to reproduce the counts behind the fused signs; `design/vedyakshara.md` records the fused-sign inventory. |

Each script states how to run it in its own docstring.

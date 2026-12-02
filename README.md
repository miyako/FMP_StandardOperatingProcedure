# 作業標準書管理 (Standard Operating Procedure Management)

A 4D project port of the Claris FileMaker sample app 「作業標準書管理」
(Standard Operating Procedure Management), rebuilt with the native 4D
project architecture: ORDA classes, `.4DForm` JSON forms and project
methods — no plug-ins, no legacy table/model UI.

## Requirements

- 4D 21.2 LTS (compatibility version `2102`)
- macOS (developed and tested on Apple silicon)

## Running

Open `Project/FMP_StandardOperatingProcedure.4DProject` in 4D. The
`On Startup` database method (`Project/Sources/Methods/Start.4dm`)
seeds the sample data on first launch and opens the Login dialog.

### Demo accounts

| Account | Password | Role |
|---------|----------|------|
| `admin` | `admin` | administrator — full access |
| `user`  | *(empty)* | operator — read-only UI |

Login accounts are hardcoded in `CheckLogin.4dm` (the FileMaker
original used FileMaker accounts; see the port mapping notes below).

## Structure

```
Project/
  FMP_StandardOperatingProcedure.4DProject   project definition
  Sources/
    catalog.4DCatalog       10 tables, structure ported from the .fp7 schema
    Classes/                Entity classes (computed attributes, save hook)
    Forms/                  11 forms (JSON .4DForm + object methods)
    Methods/                project methods (login, seeding, tests, helpers)
    Tables/                 table methods
Resources/
  sampleData.json           sample data extracted from the FileMaker original
  tests/                    compile + headless test results (generated)
scripts/
  gen_catalog.py            generates catalog.4DCatalog from the port map
  gen_forms.py              generates all 11 forms and their methods
  gen_sample_data.py        generates sampleData.json from the fmp2json dump
docs/
  ui/                       runtime screenshots of the ported UI
  Port-mapping.md           FileMaker → 4D port decisions, element by element
```

## Tests

`Test_all.4dm` is a headless test suite (23 checks): row counts against
the FileMaker source, relation navigation, computed attributes, the
save stamp hook, login roles and the category code generator. Run it
headless with tool4d:

```sh
tool4d --skip-onstartup --startup-method=Test_all \
  --project="$PWD/Project/FMP_StandardOperatingProcedure.4DProject" \
  --data="$PWD/Data/data.4DD" --create-data
```

Results are written to `Resources/tests/test_result.json`.

`compileTest.4dm` compiles the project (`arm64_macOS_lib` target) and
writes `Resources/tests/compile.json`.

## Screenshots

| Form | |
|------|---|
| ![Login](docs/ui/login.png) | ![Menu](docs/ui/menu.png) |
| ![SOP list](docs/ui/soplist.png) | ![SOP detail](docs/ui/sopdetail.png) |
| ![Revisions](docs/ui/revlist.png) | ![Categories](docs/ui/catedit.png) |
| ![Settings](docs/ui/settings.png) | |

## Provenance

- Source: FileMaker sample file 「作業標準書管理」 (FM12 era sample),
  dumped with `fmp2json` (fmptools).
- Container field contents (logo image) are not exported by `fmp2json`;
  the Settings form keeps the reference number (`09`) as provenance.
- Dates in the sample data are kept verbatim from the original (2023).

See [docs/Port-mapping.md](docs/Port-mapping.md) for the full
FileMaker → 4D mapping and the decisions taken where the two models
differ.

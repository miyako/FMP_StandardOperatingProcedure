# Port mapping — FileMaker 「作業標準書管理」 → 4D

This note records, element by element, how the FileMaker sample was
ported to the 4D project, and what was deliberately not ported. It was
written while porting, so it also doubles as a log of the chokepoints
hit with 4D 21.2.

## Source

- FileMaker Pro 12 sample file 「作業標準書管理」
- Dumped with `fmp2json` (fmptools v0.1.1); the dump provides the table
  schema, field definitions, value lists, layouts and record data.
- PUA characters (U+E000–U+F8FF, FileMaker icon/emoji glyphs) were
  stripped from labels and data.
- Container fields are **not** exported by `fmp2json`; their stored
  reference numbers are kept as text for provenance.

## Tables

| FileMaker table (TO) | 4D table | Notes |
|----------------------|----------|-------|
| 設定 (AppSettings) | `AppSettings` | single row |
| 大分類 | `CategoryL` | |
| 中分類 | `CategoryM` | FK `lCode` |
| 小分類 | `CategoryS` | FK `lCode`, `mCode` |
| 担当者 | `Persons` | |
| 資格 | `Qualifications` | |
| 作業標準書 | `SopHeaders` | |
| 明細 | `SopDetails` | FK `headerID` |
| 改訂履歴 | `Revisions` | FK `headerID` |
| 必要資格 | `RequiredQualifications` | FK `headerID`, `qualificationID` |

FileMaker serial/UUID primary keys became 4D UUID fields; the original
FileMaker row ids are preserved in a `fmId` field on every table, and
human-facing counters (文書番号 sequence, category codes) in `code` /
`seqNo` fields.

## Relationships → ORDA

FileMaker relationships became 4D **many-to-one / one-to-many
relations** declared in `catalog.4DCatalog`:

- `SopHeaders.author → Persons`, `.approver → Persons`
- `SopHeaders.details → SopDetails` (one to many)
- `SopHeaders.revisions → Revisions`
- `SopHeaders.requiredQualifications → RequiredQualifications`
- `CategoryM.l → CategoryL`, `CategoryS.m → CategoryM`
- `SopDetails.person → Persons`, `Revisions.reviser → Persons`
- `RequiredQualifications.qualification → Qualifications`

Navigation uses ORDA from form methods and list box columns
(`This.author.name`, `This.details.length`, …).

## Layouts → Forms

| FileMaker layout | 4D form |
|------------------|---------|
| ログイン | `Login` |
| メニュー | `Menu` |
| 作業標準書一覧 | `SopList` |
| 作業標準書詳細 | `SopDetail` |
| 改訂履歴一覧 | `RevisionList` |
| 改訂履歴詳細 | `RevisionForm` |
| 分類マスタ編集 | `CategoryEdit` |
| 資格マスタ編集 | `QualificationEdit` |
| 担当者マスタ編集 | `PersonEdit` |
| 設定 | `Settings` |
| About | `About` |

Value-list-bound popups became ORDA-backed dropdowns bound to
`Form.dropL` / `Form.dropM` / `Form.dropS` objects
(`{values: …; index: n}`) with cascade reset in their object methods;
the 中/小 popups are filtered by the parent selection. FileMaker's
conditional formatting and hide-calculate became `OBJECT SET ENABLED` /
`OBJECT SET ENTERABLE` calls driven by the `IsAdmin` helper.

## Scripts → Methods

| FileMaker script | 4D method |
|------------------|-----------|
| ログイン | `CheckLogin` (called from `Login` form) |
| 一覧絞り込み | `SopList_applyFilter` |
| 各種ボタン | form object methods (`btnAdd`, `btnDelete`, `btnSave`, …) |
| シード/サンプルデータ | `SeedData` (from `Resources/sampleData.json`) |

## Deliberate simplifications

1. **FileMaker accounts** — the original used FileMaker account
   authentication. The port hardcodes two demo accounts
   (`admin`/`admin`, `user`/empty) in `CheckLogin.4dm`; the role is
   stored in a shared object (`Storage.auth`) so every form can read it
   thread-safely.
2. **Approver persona** — approved revisions in the sample data were
   stamped by an account that has no matching 担当者 row; the port
   renders `reviserID = 0` as "admin".
3. **Container fields** — the logo image is not recoverable from the
   dump; `Settings` keeps the reference number (`09`) and displays a
   note explaining why.
4. **Scratch/state tables** — FileMaker globals/scratch tables used for
   transient UI state were not ported; form state lives in the `Form`
   object.
5. **OBJ1–OBJ4 placeholder text objects** — kept as static text so the
   ported layouts stay visually comparable to the originals.
6. **Dates** — kept verbatim (2023) from the sample records.

## 4D chokepoints hit during the port (21.2)

Findings that cost time and are easy to re-trip over:

- `Storage` properties must be **shared** objects/collections
  (`-10727` otherwise): `Use (Storage) Storage.auth:=New shared object(...)`.
- There is **no `DISABLE BUTTON` command** — use
  `OBJECT SET ENABLED(*; "object"; False)`.
- There is **no `lk enterable` selector** for `LISTBOX SET PROPERTY` —
  use `OBJECT SET ENTERABLE(*; "column"; False)`.
- `#DECLARE($a) -> Text` is a syntax error; the result needs a name:
  `#DECLARE($a) -> $result : Text`. A bare `return True` without a
  declared result also fails Check Syntax.
- `#DECLARE` in a **form method** is a compile error — DIALOG data
  arrives as the `Form` object.
- `Choose()` evaluates **all** branches — guard entity access with
  `If/Else` instead.
- Unset text fields on new entities are **Null**, not `""` — stamp
  hooks must test both.
- 4D has **no line continuation**; every statement is one line.
- `CONFIRM` does **not** return a value — it sets the `OK` system
  variable: `CONFIRM("...")` then `If (Not(OK=1))`.
- `DataClass` has **no** `.max()`/`.min()`/`.count()` — aggregates live
  on **entity selections** (`ds.T.all().max("field")`); and
  `entitySelection.count()` takes an attribute argument — the size of a
  selection is `.length`. `dataclass.first()` does not exist either
  (use `.all().first()`); these fail at *parse* time with error 49 /
  a modal シンタックスエラー dialog, which `ON ERR CALL` cannot catch.
- `entitySelection.delete()` exists at runtime but the 21.2 compiler
  model still reports 550.2 warnings for it; it returns nothing, so do
  not assign its result.
- Text codes compare lexicographically with `.max()` — scan numerically
  when codes are zero-padded (see `CategoryEntity_maxCode`).
- tool4d always exits 0; gate on stderr and result files, not exit codes.
  `--data` must match the project's default data file name even when
  `--create-data` is passed (`Data/data.4DD`, not another name).
- The 550.2 LSP warnings ("first/max/count/delete does not exist on
  type cs.XSelection") mix real defects (dataclass-level calls) with
  model noise (`entitySelection.delete()`); verify each empirically
  before dismissing.
- **Login → hub flow**: open the login form **modally** and let its
  default button `ACCEPT()` (sets `OK=1`); the *startup method* opens
  the menu hub with `DIALOG(...; *)` *after* the login dialog returns.
  Opening a non-modal dialog from inside another dialog does not work
  reliably: the child dialog is tied to the parent's lifetime, and
  `CANCEL`/`ACCEPT` from that context target an unpredictable dialog.
  Also give each top-level window a **distinct title** — `OpenWindow`
  reuses windows by title match, and two windows titled
  「作業標準書管理」 (login + menu) made the login button appear to
  "just close the window". `DIALOG` returning does **not** close the
  window opened by `Open form window` — `CLOSE WINDOW` it explicitly.
- **Single-line inputs** should set `"multiline": "no"` explicitly
  (multi-line ones `"yes"`); leaving it out lets 4D guess.
- Null form dataSources passed into typed `#DECLARE(... : Text)`
  parameters raise the argument-binding type error — initialize them
  in the form's On Load (`If (Form.x=Null) Form.x:=""`).
- **Canvas shrink trap**: with `rightMargin`/`bottomMargin` 0 and no
  full-bleed background, the form canvas shrinks to the
  rightmost/bottommost *object* extent — footer buttons end exactly on
  the window bottom edge. Fix: paint a full-bleed `pageBg` rectangle on
  **page 0** (visible on every page) sized to the content extent plus a
  20pt painted bottom margin; a top-level `width`/`height` does **not**
  size the window or canvas.
- **Vertical resizing**: `windowSizingY: "variable"` +
  `windowMinHeight` makes the window resizable; list boxes get
  `sizingY: "grow"`, footer buttons `sizingY: "move"`. But rectangles
  never auto-grow and `SET WINDOW RECT` fires **neither** On Resize nor
  auto-sizing (only real user drags do), so the list forms also carry a
  deterministic `On Resize` handler (`UIResize_listForm`) that lays out
  pageBg, the list box and the footer buttons from
  `GET WINDOW RECT` minus the 28pt macOS title bar; it is idempotent
  with auto-sizing. Verify resize behavior by *dragging* the window
  edge — `SET WINDOW RECT` reproduces nothing.
- **Pin `colorScheme: "light"`** on every form: the FileMaker originals
  are fixed-light designs; without pinning the macOS appearance flips
  system widget colors under them (the black-label incident).
- `var $a : Type; $b : Type` is a runtime syntax error (48) — one type
  list per declaration: `var $a; $b : Type`. `New process` takes a
  method **name** (Text), not a `Formula`, in 21.2.

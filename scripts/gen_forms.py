#!/usr/bin/env python3
"""Generates every .4DForm, form method and object method of the port.

The palette follows the proven WidgetDB port style: dark header bar, plain
buttons, non-enterable inputs as read-only value labels, entity-selection
list boxes with This.<attr> column dataSources, object-dataSource dropdowns
populated as New object("values"; ...; "index"; ...).

Run from the repository root:  python3 scripts/gen_forms.py
"""
import json
import os

FORMS = "Project/Sources/Forms"

def obj(name, **kw):
    kw.setdefault("name", name)
    return kw

def header(title, width=760):
    return {
        "headerRect": obj("headerRect", type="rectangle", left=0, top=0, width=width, height=56,
                          fill="#2C3E50", stroke="#2C3E50"),
        "headerTitle": obj("headerTitle", type="text", text=title, left=20, top=14, width=width-40,
                           height=28, fontSize=20, fontWeight="bold", stroke="#FFFFFF"),
    }

def label(name, text, left, top, width=120, align="right", color=None):
    o = obj(name, type="text", text=text, left=left, top=top, width=width, height=20,
            fontSize=13, textAlign=align)
    if color:
        o["stroke"] = color
    return o

def value(name, ds, left, top, width=200, bold=False):
    return obj(name, type="input", dataSource=ds, dataSourceTypeHint="text", left=left, top=top,
               width=width, height=24, enterable=False, borderStyle="none", hideFocusRing=True,
               fontSize=13, fontWeight="bold" if bold else "normal", multiline="no")

def button(name, text, left, top, w=110, h=32):
    return obj(name, type="button", text=text, left=left, top=top, width=w, height=h,
               events=["onClick"], method=f"ObjectMethods/{name}.4dm")

def dropdown(name, ds, left, top, w=140):
    return obj(name, type="dropdown", dataSource=ds, dataSourceTypeHint="object",
               left=left, top=top, width=w, height=26, events=["onClick"],
               method=f"ObjectMethods/{name}.4dm")

def listbox(name, left, top, w, h, columns, ds=None, sel_ds=None, events=None, method=None):
    o = obj(name, type="listbox", left=left, top=top, width=w, height=h,
            resizingMode="legacy", columns=columns)
    if sel_ds:
        o["currentItemSource"] = sel_ds
    if events:
        o["events"] = events
    if method:
        o["method"] = method
    if ds:
        o["dataSource"] = ds
        # entity selections / collections MUST be declared: without listboxType
        # "collection" the box is array-based, Form.x is never read as a
        # collection and the list stays empty with no error (21.2 LTS)
        o["listboxType"] = "collection"
    return o

def col(name, ds, width, header_text, enterable=False, align=None, halign=None):
    c = {
        "name": name, "dataSource": ds, "width": width, "minWidth": min(width, 40),
        "truncateMode": "none",
        "header": {"name": "hdr" + name[3:], "text": header_text},
    }
    if enterable:
        c["enterable"] = True
    if align:
        c["textAlign"] = align
    if halign:
        c["header"]["textAlign"] = halign
    return c

def form(name, title, width, height, objects, method=None, events=None, page1_extra=None,
         resizableY=False, bg="#FFFFFF"):
    # With margins 0 the canvas shrinks to the rightmost/bottommost OBJECT,
    # so footer buttons end exactly on the window edge ("buttons touch the
    # bottom"). A full-bleed background rectangle on page 0 sized to the
    # content extent + a 20pt painted bottom margin fixes the canvas size
    # AND paints it (page 0 shows on every page).
    bw = max(o["left"] + o["width"] for o in objects.values())
    bh = max(o["top"] + o.get("height", 0) for o in objects.values()) + 20
    page_bg = {"type": "rectangle", "name": "pageBg", "left": 0, "top": 0,
               "width": bw, "height": bh, "fill": bg, "stroke": bg}
    # resizableY: list+footer screens grow vertically — list boxes grow,
    # the bottom button row moves with the window bottom edge
    if resizableY:
        page_bg["sizingY"] = "grow"
        for o in objects.values():
            if o.get("type") == "listbox":
                o["sizingY"] = "grow"
        btns = [o for o in objects.values() if o.get("type") == "button"]
        if btns:
            maxb = max(o["top"] + o.get("height", 32) for o in btns)
            for o in btns:
                if o["top"] + o.get("height", 32) >= maxb - 40:
                    o["sizingY"] = "move"
    resize_branch = ""
    if resizableY:
        btns_all = [o for o in objects.values() if o.get("type") == "button"]
        gap = bh - max(o["top"] + o.get("height", 32) for o in btns_all)
        lb = next((n, o) for n, o in objects.items() if o.get("type") == "listbox")
        list_gap = max(o["top"] for o in btns_all) - (lb[1]["top"] + lb[1]["height"])
        # deterministic On Resize layout: 4D's sizingY grow/move applies on
        # user drags but did NOT apply on SET WINDOW RECT (measured 21.2);
        # rectangles never auto-grow. The handler is idempotent, so when
        # auto-sizing HAS already applied it recomputes the same geometry.
        spec = ";".join(f"{n},{o['left']},{o['width']}"
                        for n, o in objects.items()
                        if o.get("type") == "button"
                        and o.get("sizingY") == "move")
        resize_branch = (f'\n\t: (FORM Event.code=On Resize)\n'
                         f'\t\tUIResize_listForm("{lb[0]}"; {bw}; {lb[1]["top"]}; '
                         f'{list_gap}; {gap}; "{spec}")\n')
    # generator-side assertion: no object may reach the canvas edge
    for n, o in objects.items():
        assert o["left"] + o["width"] <= bw and o["top"] + o.get("height", 0) <= bh - 12, \
            f"{name}.{n} touches the canvas edge"
    doc = {
        "$4d": {"version": "1", "kind": "form"},
        # pinned light: the original FileMaker design is fixed-light; without
        # pinning the OS appearance flips system widget colors under it
        "colorScheme": "light",
        "windowSizingX": "fixed", "windowSizingY": "variable" if resizableY else "fixed",
        "windowMinWidth": 0, "windowMinHeight": bh if resizableY else 0,
        "windowMaxWidth": 32767, "windowMaxHeight": 32767,
        # margins 0: a non-zero margin adds a strip painted with the DEFAULT
        # form background, which seams against fixed dark backgrounds and
        # makes fixed-size forms scroll when the window is restored smaller
        "rightMargin": 0, "bottomMargin": 0,
        "events": events or ["onLoad"],
        "windowTitle": title,
        "destination": "detailScreen",
        "pages": [{"objects": {"pageBg": page_bg}}, {"objects": objects}],
    }
    if method:
        doc["method"] = "method.4dm"
    d = os.path.join(FORMS, name)
    os.makedirs(os.path.join(d, "ObjectMethods"), exist_ok=True)
    with open(os.path.join(d, "form.4DForm"), "w") as f:
        json.dump(doc, f, ensure_ascii=False, indent="\t")
        f.write("\n")
    if method:
        if resizableY:
            idx = method.rfind("End case")
            assert idx > 0, name
            method = method[:idx] + resize_branch.lstrip("\n") + method[idx:]
        with open(os.path.join(d, "method.4dm"), "w") as f:
            f.write(method)
    return d

def write_methods(d, methods):
    for fname, body in methods.items():
        with open(os.path.join(d, "ObjectMethods", fname), "w") as f:
            f.write(body)

written = []

# =========================================================================
# Login
# =========================================================================
d = form("Login", "ログイン", 480, 360, {
    "bg": obj("bg", type="rectangle", left=0, top=0, width=480, height=360,
              fill="#2C3E50", stroke="#2C3E50"),
    "titleLabel": obj("titleLabel", type="text", text="作業標準書管理", left=0, top=64,
                      width=480, height=44, fontSize=28, fontWeight="bold",
                      textAlign="center", stroke="#FFFFFF"),
    "subtitleLabel": obj("subtitleLabel", type="text",
                         text="作業標準書・改訂申請・履歴を一元管理します", left=0, top=112,
                         width=480, height=22, fontSize=13, textAlign="center", stroke="#B0BEC5"),
    "accountLabel": label("accountLabel", "アカウント", 80, 172, 100, color="#ECEFF1"),
    "accountInput": obj("accountInput", type="input", dataSource="Form.account",
                        dataSourceTypeHint="text", left=190, top=168, width=210, height=26,
                        multiline="no"),
    "passwordLabel": label("passwordLabel", "パスワード", 80, 208, 100, color="#ECEFF1"),
    "passwordInput": obj("passwordInput", type="input", dataSource="Form.password",
                         dataSourceTypeHint="text", fontFamily="%password",
                         left=190, top=204, width=210, height=26, multiline="no"),
    "btnLogin": obj("btnLogin", type="button", text="ログイン", left=190, top=252, width=210,
                    height=36, events=["onClick"], method="ObjectMethods/btnLogin.4dm"),
    "hintLabel": obj("hintLabel", type="text",
                     text="admin / admin　　user / パスワードなし", left=0, top=308, width=480,
                     height=18, fontSize=11, textAlign="center", stroke="#90A4AE"),
}, bg="#2C3E50", method='''// ログイン — form method

Case of
	: (FORM Event.code=On Load)
		// 空データ ({}) で開いたとき Form.account / Form.password は Null に
		// なる。Null のまま CheckLogin の Text パラメータに渡すと引数結合で
		// タイプエラーになるため、空文字列に初期化する。
		If (Form.account=Null)
			Form.account:=""
		End if
		If (Form.password=Null)
			Form.password:=""
		End if
End case
''', events=["onLoad"])
written.append(d)
write_methods(d, {
    "btnLogin.4dm": '''// ログイン — validate the account against the original sample credentials

var $ok : Boolean

$ok:=CheckLogin(Form.account; Form.password)
If ($ok)
	// ログインダイアログを OK=1 で閉じる。Menu ハブは起動メソッド（Start）
	// が DIALOG の返りを見て開く。ここで開くと、親ダイアログの終了時に
	// 非モーダル Dialog も破棄され、CANCEL/ACCEPT の対象も不定になる。
	ACCEPT()
Else
	ALERT("アカウントまたはパスワードが正しくありません。")
End if
''',
})

# =========================================================================
# Menu
# =========================================================================
d = form("Menu", "作業標準書管理", 480, 640, {
    "bg": obj("bg", type="rectangle", left=0, top=0, width=480, height=640,
              fill="#2C3E50", stroke="#2C3E50"),
    "titleLabel": obj("titleLabel", type="text", text="作業標準書管理", left=0, top=72,
                      width=480, height=44, fontSize=28, fontWeight="bold",
                      textAlign="center", stroke="#FFFFFF"),
    "subtitleLabel": obj("subtitleLabel", type="text",
                         text="作業標準書・分類・資格・担当者を一元管理します", left=0, top=120,
                         width=480, height=22, fontSize=13, textAlign="center", stroke="#B0BEC5"),
    "btnSops": obj("btnSops", type="button", text="作業標準書一覧", left=100, top=180, width=280,
                   height=44, events=["onClick"], method="ObjectMethods/btnSops.4dm"),
    "btnCategory": obj("btnCategory", type="button", text="分類マスタ編集", left=100, top=232,
                       width=280, height=44, events=["onClick"],
                       method="ObjectMethods/btnCategory.4dm"),
    "btnQualification": obj("btnQualification", type="button", text="資格マスタ編集", left=100,
                            top=284, width=280, height=44, events=["onClick"],
                            method="ObjectMethods/btnQualification.4dm"),
    "btnPerson": obj("btnPerson", type="button", text="担当者マスタ編集", left=100, top=336,
                     width=280, height=44, events=["onClick"],
                     method="ObjectMethods/btnPerson.4dm"),
    "btnSettings": obj("btnSettings", type="button", text="設定", left=100, top=388, width=280,
                       height=44, events=["onClick"], method="ObjectMethods/btnSettings.4dm"),
    "btnAbout": obj("btnAbout", type="button", text="About", left=100, top=440, width=280,
                    height=44, events=["onClick"], method="ObjectMethods/btnAbout.4dm"),
    "btnQuit": obj("btnQuit", type="button", text="終了", left=100, top=492, width=280,
                   height=44, action="quit"),
}, bg="#2C3E50", method='''// Menu — form method

If (FORM Event.code=On Load)
	// master-editing and settings are administrator-only, as in the original
	If (Not(IsAdmin()))
		OBJECT SET ENABLED(*; "btnCategory"; False)
		OBJECT SET ENABLED(*; "btnQualification"; False)
		OBJECT SET ENABLED(*; "btnPerson"; False)
		OBJECT SET ENABLED(*; "btnSettings"; False)
	End if
End if
''')
written.append(d)
write_methods(d, {
    "btnSops.4dm": '''// 作業標準書一覧

OpenWindow("SopList"; "作業標準書一覧"; New object(); False)
''',
    "btnCategory.4dm": '''// 分類マスタ編集

OpenWindow("CategoryEdit"; "分類マスタ編集"; New object(); True)
''',
    "btnQualification.4dm": '''// 資格マスタ編集

OpenWindow("QualificationEdit"; "資格マスタ編集"; New object(); True)
''',
    "btnPerson.4dm": '''// 担当者マスタ編集

OpenWindow("PersonEdit"; "担当者マスタ編集"; New object(); True)
''',
    "btnSettings.4dm": '''// 設定

OpenWindow("Settings"; "設定"; New object(); True)
''',
    "btnAbout.4dm": '''// About

OpenWindow("About"; "About"; New object(); True)
''',
})

# =========================================================================
# SopList
# =========================================================================
d = form("SopList", "作業標準書一覧", 780, 620, {
    **header("作業標準書一覧", 760),
    "lblL": label("lblL", "大分類", 20, 70, 60, "left"),
    "dropL": dropdown("dropL", "Form.dropL", 84, 66, 120),
    "lblM": label("lblM", "中分類", 220, 70, 60, "left"),
    "dropM": dropdown("dropM", "Form.dropM", 284, 66, 120),
    "lblS": label("lblS", "小分類", 420, 70, 60, "left"),
    "dropS": dropdown("dropS", "Form.dropS", 484, 66, 120),
    "lblTitle": label("lblTitle", "作業標準書名", 20, 102, 90, "left"),
    "searchInput": obj("searchInput", type="input", dataSource="Form.searchText",
                       multiline="no",
                       dataSourceTypeHint="text", left=114, top=98, width=210, height=26,
                       placeholder="名称を検索"),
    "btnSearch": button("btnSearch", "検索", 340, 96, 80),
    "countLabel": value("countLabel", "Form.countText", 640, 66, 100),
    "lbSops": listbox("lbSops", 20, 136, 720, 360,
                      [
                          col("colNo", "This.seqNo", 50, "No", align="center", halign="center"),
                          col("colInUse", "This.inUse", 60, "使用中", align="center"),
                          col("colDocNo", "This.docNo", 80, "文書番号"),
                          col("colTitle", "This.title", 180, "作業標準書名"),
                          col("colAuthor", "This.author.name", 90, "作成者"),
                          col("colCreated", "This.createdDate", 90, "作成日"),
                          col("colApprover", "This.approver.name", 90, "承認者"),
                          col("colApproved", "This.approvedDate", 90, "承認日"),
                          col("colRevCount", "This.appliedCount", 60, "改訂", align="center"),
                      ],
                      ds="Form.sops", sel_ds="Form.selected",
                      events=["onDoubleClick"], method="ObjectMethods/lbSops.4dm"),
    "btnBack": button("btnBack", "戻る", 20, 520, 80),
    "btnSearch2": button("btnSort", "No並替", 110, 520, 90),
    "btnAdd": button("btnAdd", "追加", 210, 520, 80),
    "btnDetail": button("btnDetail", "明細", 300, 520, 80),
    "btnDelete": button("btnDelete", "削除", 390, 520, 80),
    "btnApply": button("btnApply", "申請", 480, 520, 80),
    "btnHistory": button("btnHistory", "履歴", 570, 520, 80),
}, resizableY=True, method='''// 作業標準書一覧 — form method

Case of
	: (FORM Event.code=On Load)
		// category dropdowns: 全て + the master values
		Form.dropL:=New object("values"; New collection("全て").concat(ds.CategoryL.all().orderBy("code asc").toCollection("name")); "index"; 0)
		Form.dropM:=New object("values"; New collection("全て"); "index"; 0)
		Form.dropS:=New object("values"; New collection("全て"); "index"; 0)
		SopList_applyFilter()
		// 削除 is administrator-only, as in the original
		If (Not(IsAdmin()))
			OBJECT SET ENABLED(*; "btnDelete"; False)
		End if
End case
''')
written.append(d)
write_methods(d, {
    "lbSops.4dm": '''// list box: double click opens the SOP detail

If (FORM Event.code=On Double Clicked)
	If (Form.selected#Null)
		OpenWindow("SopDetail"; Form.selected.docNo+" "+Form.selected.title; New object("header"; Form.selected); True)
		SopList_applyFilter()
	End if
End if
''',
    "btnSearch.4dm": '''// 検索 — apply the category and name filters

SopList_applyFilter()
''',
    "btnSort.4dm": '''// No並替 — toggle the No sort direction

If (Form.sortDesc=True)
	Form.sops:=Form.sops.orderBy("seqNo asc")
	Form.sortDesc:=False
Else
	Form.sops:=Form.sops.orderBy("seqNo desc")
	Form.sortDesc:=True
End if
''',
    "btnBack.4dm": '''// 戻る

ACCEPT()
''',
    "btnAdd.4dm": '''// 追加 — create a new SOP header and open its detail

var $e : Object
var $max : Real

$max:=ds.SopHeaders.all().max("seqNo")
If ($max=Null)
	$max:=0
End if
$e:=ds.SopHeaders.new()
$e.seqNo:=$max+1
$e.fmId:=Generate UUID()
var $seq : Integer
$seq:=ds.SopHeaders.all().length+1
$e.fmNo:=String($max+1)
$e.docNo:=String(Year of(Current date)%100)+"-"+String($seq; "000")
$e.title:="新規作業標準書"
$e.createdDate:=Current date
$e.inUse:=True
OpenWindow("SopDetail"; $e.docNo+" "+$e.title; New object("header"; $e); True)
SopList_applyFilter()
''',
    "btnDetail.4dm": '''// 明細 — open the selected SOP

If (Form.selected=Null)
	ALERT("作業標準書を選択してください。")
	return
End if
OpenWindow("SopDetail"; Form.selected.docNo+" "+Form.selected.title; New object("header"; Form.selected); True)
SopList_applyFilter()
''',
    "btnDelete.4dm": '''// 削除 — delete the selected SOP and its children (administrator only)

var $status : Object

If (Form.selected=Null)
	ALERT("作業標準書を選択してください。")
	return
End if
CONFIRM(Form.selected.docNo+" "+Form.selected.title+" を削除しますか？")
If (Not(OK=1))
	return
End if
ds.SopDetails.query("headerID = :1"; Form.selected.ID).delete()
ds.Revisions.query("headerID = :1"; Form.selected.ID).delete()
ds.RequiredQualifications.query("headerID = :1"; Form.selected.ID).delete()
$status:=Form.selected.delete()
If (Not($status.success))
	ALERT("削除に失敗しました: "+$status.errors[0].message)
	return
End if
Form.selected:=Null
SopList_applyFilter()
''',
    "btnApply.4dm": '''// 申請 — apply for a revision of the selected SOP

If (Form.selected=Null)
	ALERT("作業標準書を選択してください。")
	return
End if
OpenWindow("RevisionForm"; "改訂申請"; New object("header"; Form.selected); True)
SopList_applyFilter()
''',
    "btnHistory.4dm": '''// 履歴 — revision history of the selected SOP

If (Form.selected=Null)
	ALERT("作業標準書を選択してください。")
	return
End if
OpenWindow("RevisionList"; "改訂履歴"; New object("header"; Form.selected); True)
''',
    "dropL.4dm": '''// 大分類 dropdown: repopulate the 中/小 dropdowns and refilter

If (FORM Event.code=On Clicked)
	var $e : Object
	If (Form.dropL.index>0)
		$e:=ds.CategoryL.query("name = :1"; Form.dropL.currentValue).first()
		If ($e#Null)
			Form.dropM:=New object("values"; New collection("全て").concat(ds.CategoryM.query("lCode = :1"; $e.code).orderBy("code asc").toCollection("name")); "index"; 0)
		End if
	Else
		Form.dropM:=New object("values"; New collection("全て"); "index"; 0)
	End if
	Form.dropS:=New object("values"; New collection("全て"); "index"; 0)
	SopList_applyFilter()
End if
''',
    "dropM.4dm": '''// 中分類 dropdown: repopulate the 小 dropdown and refilter

If (FORM Event.code=On Clicked)
	var $e : Object
	If (Form.dropM.index>0)
		$e:=ds.CategoryM.query("name = :1"; Form.dropM.currentValue).first()
		If ($e#Null)
			Form.dropS:=New object("values"; New collection("全て").concat(ds.CategoryS.query("mCode = :1"; $e.code).orderBy("code asc").toCollection("name")); "index"; 0)
		End if
	Else
		Form.dropS:=New object("values"; New collection("全て"); "index"; 0)
	End if
	SopList_applyFilter()
End if
''',
    "dropS.4dm": '''// 小分類 dropdown: refilter

If (FORM Event.code=On Clicked)
	SopList_applyFilter()
End if
''',
})
# =========================================================================
# SopDetail
# =========================================================================
d = form("SopDetail", "作業標準書", 780, 680, {
    **header("作業標準書", 760),
    "lblDocNo": label("lblDocNo", "文書番号", 20, 68, 80),
    "valDocNo": value("valDocNo", "Form.docNoText", 104, 66, 90, bold=True),
    "lblTitle": label("lblTitle", "作業標準書名", 210, 68, 100),
    "valTitle": value("valTitle", "Form.titleText", 314, 66, 300, bold=True),
    "lblCat": label("lblCat", "分類", 20, 98, 80),
    "valCat": value("valCat", "Form.catText", 104, 96, 510),
    "lblAuthor": label("lblAuthor", "作成者", 20, 128, 80),
    "valAuthor": value("valAuthor", "Form.authorText", 104, 126, 160),
    "lblCreated": label("lblCreated", "作成日", 280, 128, 60),
    "valCreated": value("valCreated", "Form.createdText", 344, 126, 100),
    "lblApprover": label("lblApprover", "承認者", 460, 128, 60),
    "valApprover": value("valApprover", "Form.approverText", 524, 126, 100),
    "lblApproved": label("lblApproved", "承認日", 622, 128, 60),
    "valApproved": value("valApproved", "Form.approvedText", 686, 126, 86),
    "chkInUse": obj("chkInUse", type="checkbox", dataSource="Form.header.inUse",
                    text="使用中", left=20, top=158, width=90, height=22,
                    events=["onClick"], method="ObjectMethods/chkInUse.4dm"),
    "lblQuals": label("lblQuals", "必要資格", 130, 158, 70, "left"),
    "valQuals": value("valQuals", "Form.qualsText", 204, 156, 450),
    "lblDetails": label("lblDetails", "作業項目", 20, 190, 100, "left", color="#37474F"),
    "lbDetails": listbox("lbDetails", 20, 212, 720, 330,
                         [
                             col("colNo", "This.seqNo", 50, "No", align="center", halign="center"),
                             col("colItem", "This.workItem", 150, "作業項目", enterable=True),
                             col("colStep", "This.step", 240, "作業手順", enterable=True),
                             col("colCritical", "This.criticalPoint", 150, "急所", enterable=True),
                             col("colNotes", "This.notes", 90, "備考", enterable=True),
                             col("colInUse", "This.inUse", 40, "使用", align="center"),
                         ],
                         ds="Form.details", sel_ds="Form.selectedDetail"),
    "btnBack": button("btnBack", "戻る", 20, 600, 80),
    "btnSave": button("btnSave", "保存", 110, 600, 80),
    "btnAddDetail": button("btnAddDetail", "項目追加", 200, 600, 90),
    "btnDeleteDetail": button("btnDeleteDetail", "項目削除", 300, 600, 90),
    "btnApply": button("btnApply", "申請", 390, 600, 80),
    "btnHistory": button("btnHistory", "履歴", 480, 600, 80),
}, resizableY=True, method='''// 作業標準書 — form method

var $l; $m; $s : Object
var $quals : Collection
var $rq : Object

Case of
	: (FORM Event.code=On Load)
		// bind the grid first: everything below must not leave Form.details
		// unset (btnAddDetail/btnSave read it)
		Form.details:=Form.header.details.orderBy("seqNo asc")
		Form.docNoText:=Form.header.docNo
		Form.titleText:=Form.header.title
		// 分類 大/中/小 names resolved from the codes; a NEW header has Null
		// codes, the query then matches nothing and first() is Null
		$l:=ds.CategoryL.query("code = :1"; Form.header.lCode).first()
		$m:=ds.CategoryM.query("code = :1"; Form.header.mCode).first()
		$s:=ds.CategoryS.query("code = :1"; Form.header.sCode).first()
		Form.catText:=""
		If ($l#Null)
			Form.catText:=$l.name
		End if
		If ($m#Null)
			Form.catText:=Form.catText+" / "+$m.name
		End if
		If ($s#Null)
			Form.catText:=Form.catText+" / "+$s.name
		End if
		// Choose() evaluates every branch, so entity access on an unset FK
		// (get(0) is Null) must be kept out of the unselected branch.
		// authorID/approverID are Null on a new header and Null#0 is True,
		// so the entity itself must be Null-checked before .name
		Form.authorText:=""
		Form.approverText:="未承認"
		Form.approvedText:=""
		Form.createdText:=""
		If (Form.header.createdDate#Null)
			Form.createdText:=String(Form.header.createdDate; ISO date)
		End if
		If (Form.header.authorID#0)
			var $author : Object
			$author:=ds.Persons.get(Form.header.authorID)
			If ($author#Null)
				Form.authorText:=$author.name
			End if
		End if
		If (Form.header.approverID#0)
			var $approver : Object
			$approver:=ds.Persons.get(Form.header.approverID)
			If ($approver#Null)
				Form.approverText:=$approver.name
				If (Form.header.approvedDate#Null)
					Form.approvedText:=String(Form.header.approvedDate; ISO date)
				End if
			End if
		End if
		// 必要資格 names
		$quals:=New collection()
		For each ($rq; ds.RequiredQualifications.query("headerID = :1"; Form.header.ID))
			$quals.push(ds.Qualifications.get($rq.qualificationID).name)
		End for each
		Form.qualsText:=$quals.join("、")
		// the detail grid is editable for the administrator only
		If (Not(IsAdmin()))
			OBJECT SET ENTERABLE(*; "colItem"; False)
			OBJECT SET ENTERABLE(*; "colStep"; False)
			OBJECT SET ENTERABLE(*; "colCritical"; False)
			OBJECT SET ENTERABLE(*; "colNotes"; False)
			OBJECT SET ENABLED(*; "btnSave"; False)
			OBJECT SET ENABLED(*; "btnAddDetail"; False)
			OBJECT SET ENABLED(*; "btnDeleteDetail"; False)
			OBJECT SET ENABLED(*; "chkInUse"; False)
		End if
End case
''')
written.append(d)
write_methods(d, {
    "chkInUse.4dm": '''// 使用中 checkbox: the entity attribute binding updates Form.header.inUse
''',
    "btnBack.4dm": '''// 戻る

ACCEPT()
''',
    "btnSave.4dm": '''// 保存 — save the header and any edited detail rows

var $status : Object
var $e : Object

If (Form.header.fmId="")
	Form.header.fmId:=Replace string(Generate UUID; "-"; "")
End if
If (Form.header.createdAt="")
	Form.header.createdAt:=Stamp_Now()
	Form.header.createdBy:=Storage.auth.role
End if
Form.header.modifiedAt:=Stamp_Now()
Form.header.modifiedBy:=Storage.auth.role
If (Form.details=Null)
	Form.details:=Form.header.details.orderBy("seqNo asc")
End if
$status:=Form.header.save()
If (Not($status.success))
	ALERT("保存に失敗しました: "+$status.errors[0].message)
	return
End if
For each ($e; Form.details)
	$status:=$e.save()
	If (Not($status.success))
		ALERT("明細の保存に失敗しました: "+$status.errors[0].message)
		return
	End if
End for each
Form.details:=Form.header.details.orderBy("seqNo asc")
''',
    "btnAddDetail.4dm": '''// 項目追加 — append a new step row to this SOP

var $e : Object
var $status : Object
var $max : Real

If (Form.header=Null)
	ALERT("先に作業標準書を保存してください。")
	return
End if
If (Form.details=Null)
	Form.details:=Form.header.details.orderBy("seqNo asc")
End if
$e:=ds.SopDetails.new()
$e.fmId:=Replace string(Generate UUID; "-"; "")
$e.headerID:=Form.header.ID
$max:=Form.details.max("seqNo")
If ($max=Null)
	$max:=0
End if
$e.seqNo:=$max+1
$e.workItem:="新規作業項目"
$e.step:=""
$e.criticalPoint:=""
$e.notes:=""
$e.inUse:=True
$status:=$e.save()
If (Not($status.success))
	ALERT("追加に失敗しました: "+$status.errors[0].message)
	return
End if
Form.details:=Form.header.details.orderBy("seqNo asc")
''',
    "btnDeleteDetail.4dm": '''// 項目削除 — delete the selected step row and renumber

var $status : Object
var $e : Object
var $i : Integer

If (Form.selectedDetail=Null)
	ALERT("作業項目を選択してください。")
	return
End if
CONFIRM("No."+String(Form.selectedDetail.seqNo)+" を削除しますか？")
If (Not(OK=1))
	return
End if
$status:=Form.selectedDetail.delete()
If (Not($status.success))
	ALERT("削除に失敗しました: "+$status.errors[0].message)
	return
End if
$i:=1
For each ($e; Form.header.details.orderBy("seqNo asc"))
	$e.seqNo:=$i
	$e.save()
	$i:=$i+1
End for each
Form.selectedDetail:=Null
Form.details:=Form.header.details.orderBy("seqNo asc")
''',
    "btnApply.4dm": '''// 申請 — apply for a revision of this SOP

OpenWindow("RevisionForm"; "改訂申請"; New object("header"; Form.header); True)
''',
    "btnHistory.4dm": '''// 履歴 — revision history of this SOP

OpenWindow("RevisionList"; "改訂履歴"; New object("header"; Form.header); True)
''',
})

# =========================================================================
# RevisionList (改訂履歴)
# =========================================================================
d = form("RevisionList", "改訂履歴", 780, 560, {
    **header("改訂履歴", 760),
    "lblDocNo": label("lblDocNo", "文書番号", 20, 68, 80),
    "valDocNo": value("valDocNo", "Form.docNoText", 104, 66, 90, bold=True),
    "lblTitle": label("lblTitle", "作業標準書名", 210, 68, 100),
    "valTitle": value("valTitle", "Form.titleText", 314, 66, 300, bold=True),
    "lbRevisions": listbox("lbRevisions", 20, 104, 720, 330,
                           [
                               col("colRevNo", "This.revNo", 60, "改訂", align="center", halign="center"),
                               col("colApplyDate", "This.applyDate", 100, "申請日"),
                               col("colApplicant", "This.applicant.name", 100, "申請者"),
                               col("colContent", "This.content", 180, "内容"),
                               col("colReason", "This.reason", 140, "理由"),
                               col("colState", "This.stateText", 70, "状態", align="center"),
                               col("colRevisedDate", "This.revisedDate", 100, "改訂日"),
                               col("colReviser", "This.reviserText", 90, "改訂者"),
                           ],
                           ds="Form.revisions", sel_ds="Form.selected"),
    "btnBack": button("btnBack", "戻る", 20, 470, 80),
    "btnApprove": button("btnApprove", "承認", 110, 470, 80),
}, resizableY=True, method='''// 改訂履歴 — form method

Case of
	: (FORM Event.code=On Load)
		Form.docNoText:=Form.header.docNo
		Form.titleText:=Form.header.title
		Form.revisions:=ds.Revisions.query("headerID = :1"; Form.header.ID).orderBy("revNo asc")
		If (Not(IsAdmin()))
			OBJECT SET ENABLED(*; "btnApprove"; False)
		End if
End case
''')
written.append(d)
write_methods(d, {
    "btnBack.4dm": '''// 戻る

ACCEPT()
''',
    "btnApprove.4dm": '''// 承認 — approve the selected pending revision application (administrator only)

var $status : Object

If (Form.selected=Null)
	ALERT("申請を選択してください。")
	return
End if
If (Form.selected.applied)
	ALERT("この申請は既に改訂済です。")
	return
End if
CONFIRM("改訂 "+String(Form.selected.revNo)+" を承認しますか？")
If (Not(OK=1))
	return
End if
Form.selected.revisedDate:=Current date
Form.selected.reviserID:=0  // approved by the admin account (no 担当者 record)
Form.selected.modifiedAt:=Stamp_Now()
Form.selected.modifiedBy:=Storage.auth.role
$status:=Form.selected.save()
If (Not($status.success))
	ALERT("保存に失敗しました: "+$status.errors[0].message)
	return
End if
Form.revisions:=ds.Revisions.query("headerID = :1"; Form.header.ID).orderBy("revNo asc")
''',
})

# =========================================================================
# RevisionForm (改訂申請)
# =========================================================================
d = form("RevisionForm", "改訂申請", 500, 460, {
    **header("改訂申請", 480),
    "lblDocNo": label("lblDocNo", "文書番号", 20, 68, 90),
    "valDocNo": value("valDocNo", "Form.docNoText", 114, 66, 100, bold=True),
    "lblTitle": label("lblTitle", "作業標準書名", 20, 98, 90),
    "valTitle": value("valTitle", "Form.titleText", 114, 96, 340, bold=True),
    "lblApplicant": label("lblApplicant", "申請者", 20, 138, 90),
    "dropPerson": dropdown("dropPerson", "Form.dropPerson", 114, 134, 200),
    "lblContent": label("lblContent", "内容", 20, 178, 90),
    "contentInput": obj("contentInput", type="input", dataSource="Form.content",
                        dataSourceTypeHint="text", left=114, top=174, width=340, height=60,
                        multiline="yes", verticalAlign="top"),
    "lblReason": label("lblReason", "理由", 20, 248, 90),
    "reasonInput": obj("reasonInput", type="input", dataSource="Form.reason",
                       dataSourceTypeHint="text", left=114, top=244, width=340, height=60,
                       multiline="yes", verticalAlign="top"),
    "btnSubmit": obj("btnSubmit", type="button", text="申請する", left=114, top=330, width=120,
                     height=36, events=["onClick"], method="ObjectMethods/btnSubmit.4dm"),
    "btnCancel": obj("btnCancel", type="button", text="キャンセル", left=250, top=330, width=120,
                     height=36, events=["onClick"], method="ObjectMethods/btnCancel.4dm"),
}, method='''// 改訂申請 — form method

Case of
	: (FORM Event.code=On Load)
		Form.docNoText:=Form.header.docNo
		Form.titleText:=Form.header.title
		Form.dropPerson:=New object("values"; ds.Persons.all().orderBy("seqNo asc").toCollection("name"); "index"; 0)
		Form.content:=""
		Form.reason:=""
End case
''')
written.append(d)
write_methods(d, {
    "btnSubmit.4dm": '''// 申請する — create a pending revision application

var $e : Object
var $status : Object
var $person : Object
var $max : Real

If (Form.content="")
	ALERT("内容を入力してください。")
	return
End if
$person:=ds.Persons.query("name = :1"; Form.dropPerson.currentValue).first()
$max:=ds.Revisions.query("headerID = :1"; Form.header.ID).max("revNo")
If ($max=Null)
	$max:=0
End if
$e:=ds.Revisions.new()
$e.fmId:=Replace string(Generate UUID; "-"; "")
$e.headerID:=Form.header.ID
$e.revNo:=$max+1
$e.applyDate:=Current date
$e.applicantID:=$person.ID
$e.content:=Form.content
$e.reason:=Form.reason
$e.applied:=False
$e.createdAt:=Stamp_Now()
$e.createdBy:=Storage.auth.role
$status:=$e.save()
If (Not($status.success))
	ALERT("保存に失敗しました: "+$status.errors[0].message)
	return
End if
ACCEPT()
''',
    "btnCancel.4dm": '''// キャンセル

CANCEL()
''',
})


# =========================================================================
# CategoryEdit (分類マスタ編集)
# =========================================================================
d = form("CategoryEdit", "分類マスタ編集", 780, 560, {
    **header("分類マスタ編集", 760),
    "lblL": label("lblL", "大分類", 20, 68, 220, "left"),
    "lbL": listbox("lbL", 20, 92, 220, 300,
                   [col("colLCode", "This.code", 50, "ID", align="center", halign="center"),
                    col("colLName", "This.name", 150, "分類大", enterable=True)],
                   ds="Form.lList", sel_ds="Form.selL"),
    "btnAddL": button("btnAddL", "追加", 20, 400, 90),
    "btnDelL": button("btnDelL", "削除", 120, 400, 90),
    "lblM": label("lblM", "中分類", 260, 68, 220, "left"),
    "lbM": listbox("lbM", 260, 92, 220, 300,
                   [col("colMCode", "This.code", 50, "ID", align="center", halign="center"),
                    col("colMName", "This.name", 150, "分類中", enterable=True)],
                   ds="Form.mList", sel_ds="Form.selM"),
    "btnAddM": button("btnAddM", "追加", 260, 400, 90),
    "btnDelM": button("btnDelM", "削除", 360, 400, 90),
    "lblS": label("lblS", "小分類", 520, 68, 220, "left"),
    "lbS": listbox("lbS", 520, 92, 220, 300,
                   [col("colSCode", "This.code", 50, "ID", align="center", halign="center"),
                    col("colSName", "This.name", 150, "分類小", enterable=True)],
                   ds="Form.sList", sel_ds="Form.selS"),
    "btnAddS": button("btnAddS", "追加", 520, 400, 90),
    "btnDelS": button("btnDelS", "削除", 620, 400, 90),
    "btnSave": button("btnSave", "保存", 20, 470, 100),
    "btnBack": button("btnBack", "戻る", 130, 470, 80),
}, method='''// 分類マスタ編集 — form method

Case of
	: (FORM Event.code=On Load)
		Form.lList:=ds.CategoryL.all().orderBy("code asc")
		Form.mList:=ds.CategoryM.all().orderBy("lCode asc, code asc")
		Form.sList:=ds.CategoryS.all().orderBy("lCode asc, mCode asc, code asc")
		If (Not(IsAdmin()))
			OBJECT SET ENABLED(*; "btnSave"; False)
			OBJECT SET ENABLED(*; "btnAddL"; False)
			OBJECT SET ENABLED(*; "btnDelL"; False)
			OBJECT SET ENABLED(*; "btnAddM"; False)
			OBJECT SET ENABLED(*; "btnDelM"; False)
			OBJECT SET ENABLED(*; "btnAddS"; False)
			OBJECT SET ENABLED(*; "btnDelS"; False)
			OBJECT SET ENTERABLE(*; "colLName"; False)
			OBJECT SET ENTERABLE(*; "colMName"; False)
			OBJECT SET ENTERABLE(*; "colSName"; False)
		End if
End case
''')
written.append(d)
write_methods(d, {
    "btnSave.4dm": '''// 保存 — save every edited category row

var $status : Object
var $e : Object

For each ($e; Form.lList)
	$status:=CategoryEntity_save($e; Storage.auth.role)
	If (Not($status.success))
		ALERT("保存に失敗しました: "+$status.errors[0].message)
		return
	End if
End for each
For each ($e; Form.mList)
	$status:=CategoryEntity_save($e; Storage.auth.role)
	If (Not($status.success))
		ALERT("保存に失敗しました: "+$status.errors[0].message)
		return
	End if
End for each
For each ($e; Form.sList)
	$status:=CategoryEntity_save($e; Storage.auth.role)
	If (Not($status.success))
		ALERT("保存に失敗しました: "+$status.errors[0].message)
		return
	End if
End for each
ALERT("保存しました。")
''',
    "btnBack.4dm": '''// 戻る

ACCEPT()
''',
    "btnAddL.4dm": '''// 大分類 追加

var $e : Object
var $max : Real

$max:=CategoryEntity_maxCode(ds.CategoryL)
$e:=ds.CategoryL.new()
$e.fmId:=Replace string(Generate UUID; "-"; "")
$e.code:=String($max+1)
$e.name:="新規分類"
$e.createdAt:=Stamp_Now()
$e.createdBy:=Storage.auth.role
CategoryEntity_save($e; Storage.auth.role)
Form.lList:=ds.CategoryL.all().orderBy("code asc")
''',
    "btnDelL.4dm": '''// 大分類 削除 — cascades to its 中/小 rows

var $status : Object

If (Form.selL=Null)
	ALERT("大分類を選択してください。")
	return
End if
CONFIRM("大分類 "+Form.selL.name+" とその中/小分類を削除しますか？")
If (Not(OK=1))
	return
End if
ds.CategoryS.query("lCode = :1"; Form.selL.code).delete()
ds.CategoryM.query("lCode = :1"; Form.selL.code).delete()
$status:=Form.selL.delete()
If (Not($status.success))
	ALERT("削除に失敗しました: "+$status.errors[0].message)
	return
End if
Form.selL:=Null
Form.lList:=ds.CategoryL.all().orderBy("code asc")
Form.mList:=ds.CategoryM.all().orderBy("lCode asc, code asc")
Form.sList:=ds.CategoryS.all().orderBy("lCode asc, mCode asc, code asc")
''',
    "btnAddM.4dm": '''// 中分類 追加 — under the selected 大分類

var $e : Object

If (Form.selL=Null)
	ALERT("上位の大分類を選択してください。")
	return
End if
$e:=ds.CategoryM.new()
$e.fmId:=Replace string(Generate UUID; "-"; "")
$e.lCode:=Form.selL.code
$e.code:=String(CategoryEntity_maxCode(ds.CategoryM)+1)
$e.name:="新規分類"
$e.createdAt:=Stamp_Now()
$e.createdBy:=Storage.auth.role
CategoryEntity_save($e; Storage.auth.role)
Form.mList:=ds.CategoryM.all().orderBy("lCode asc, code asc")
''',
    "btnDelM.4dm": '''// 中分類 削除 — cascades to its 小 rows

var $status : Object

If (Form.selM=Null)
	ALERT("中分類を選択してください。")
	return
End if
CONFIRM("中分類 "+Form.selM.name+" とその小分類を削除しますか？")
If (Not(OK=1))
	return
End if
ds.CategoryS.query("lCode = :1 and mCode = :2"; Form.selM.lCode; Form.selM.code).delete()
$status:=Form.selM.delete()
If (Not($status.success))
	ALERT("削除に失敗しました: "+$status.errors[0].message)
	return
End if
Form.selM:=Null
Form.mList:=ds.CategoryM.all().orderBy("lCode asc, code asc")
Form.sList:=ds.CategoryS.all().orderBy("lCode asc, mCode asc, code asc")
''',
    "btnAddS.4dm": '''// 小分類 追加 — under the selected 中分類

var $e : Object

If (Form.selM=Null)
	ALERT("上位の中分類を選択してください。")
	return
End if
$e:=ds.CategoryS.new()
$e.fmId:=Replace string(Generate UUID; "-"; "")
$e.lCode:=Form.selM.lCode
$e.mCode:=Form.selM.code
$e.code:=String(CategoryEntity_maxCode(ds.CategoryS)+1)
$e.name:="新規分類"
$e.createdAt:=Stamp_Now()
$e.createdBy:=Storage.auth.role
CategoryEntity_save($e; Storage.auth.role)
Form.sList:=ds.CategoryS.all().orderBy("lCode asc, mCode asc, code asc")
''',
    "btnDelS.4dm": '''// 小分類 削除

var $status : Object

If (Form.selS=Null)
	ALERT("小分類を選択してください。")
	return
End if
CONFIRM("小分類 "+Form.selS.name+" を削除しますか？")
If (Not(OK=1))
	return
End if
$status:=Form.selS.delete()
If (Not($status.success))
	ALERT("削除に失敗しました: "+$status.errors[0].message)
	return
End if
Form.selS:=Null
Form.sList:=ds.CategoryS.all().orderBy("lCode asc, mCode asc, code asc")
''',
})

# =========================================================================
# QualificationEdit (資格マスタ編集)
# =========================================================================
d = form("QualificationEdit", "資格マスタ編集", 500, 560, {
    **header("資格マスタ編集", 480),
    "lbQuals": listbox("lbQuals", 20, 68, 440, 380,
                       [col("colCode", "This.code", 60, "ID", align="center", halign="center"),
                        col("colName", "This.name", 360, "資格名", enterable=True)],
                       ds="Form.quals", sel_ds="Form.selected"),
    "btnAdd": button("btnAdd", "追加", 20, 460, 90),
    "btnDelete": button("btnDelete", "削除", 120, 460, 90),
    "btnSave": button("btnSave", "保存", 220, 460, 90),
    "btnBack": button("btnBack", "戻る", 320, 460, 80),
}, resizableY=True, method='''// 資格マスタ編集 — form method

Case of
	: (FORM Event.code=On Load)
		Form.quals:=ds.Qualifications.all().orderBy("code asc")
		If (Not(IsAdmin()))
			OBJECT SET ENABLED(*; "btnAdd"; False)
			OBJECT SET ENABLED(*; "btnDelete"; False)
			OBJECT SET ENABLED(*; "btnSave"; False)
			OBJECT SET ENTERABLE(*; "colName"; False)
		End if
End case
''')
written.append(d)
write_methods(d, {
    "btnAdd.4dm": '''// 追加

var $e : Object

$e:=ds.Qualifications.new()
$e.fmId:=Replace string(Generate UUID; "-"; "")
$e.code:=String(CategoryEntity_maxCode(ds.Qualifications)+1)
$e.name:="新規資格"
$e.createdAt:=Stamp_Now()
$e.createdBy:=Storage.auth.role
CategoryEntity_save($e; Storage.auth.role)
Form.quals:=ds.Qualifications.all().orderBy("code asc")
''',
    "btnDelete.4dm": '''// 削除 — also drops the 必要資格 rows that reference it

var $status : Object

If (Form.selected=Null)
	ALERT("資格を選択してください。")
	return
End if
CONFIRM("資格 "+Form.selected.name+" を削除しますか？")
If (Not(OK=1))
	return
End if
ds.RequiredQualifications.query("qualificationID = :1"; Form.selected.ID).delete()
$status:=Form.selected.delete()
If (Not($status.success))
	ALERT("削除に失敗しました: "+$status.errors[0].message)
	return
End if
Form.selected:=Null
Form.quals:=ds.Qualifications.all().orderBy("code asc")
''',
    "btnSave.4dm": '''// 保存

var $status : Object
var $e : Object

For each ($e; Form.quals)
	$status:=CategoryEntity_save($e; Storage.auth.role)
	If (Not($status.success))
		ALERT("保存に失敗しました: "+$status.errors[0].message)
		return
	End if
End for each
ALERT("保存しました。")
''',
    "btnBack.4dm": '''// 戻る

ACCEPT()
''',
})

# =========================================================================
# PersonEdit (担当者マスタ編集)
# =========================================================================
d = form("PersonEdit", "担当者マスタ編集", 500, 560, {
    **header("担当者マスタ編集", 480),
    "lbPersons": listbox("lbPersons", 20, 68, 440, 380,
                         [col("colNo", "This.seqNo", 60, "No", align="center", halign="center"),
                          col("colName", "This.name", 360, "担当者名", enterable=True)],
                         ds="Form.persons", sel_ds="Form.selected"),
    "btnAdd": button("btnAdd", "追加", 20, 460, 90),
    "btnDelete": button("btnDelete", "削除", 120, 460, 90),
    "btnSave": button("btnSave", "保存", 220, 460, 90),
    "btnBack": button("btnBack", "戻る", 320, 460, 80),
}, resizableY=True, method='''// 担当者マスタ編集 — form method

Case of
	: (FORM Event.code=On Load)
		Form.persons:=ds.Persons.all().orderBy("seqNo asc")
		If (Not(IsAdmin()))
			OBJECT SET ENABLED(*; "btnAdd"; False)
			OBJECT SET ENABLED(*; "btnDelete"; False)
			OBJECT SET ENABLED(*; "btnSave"; False)
			OBJECT SET ENTERABLE(*; "colName"; False)
		End if
End case
''')
written.append(d)
write_methods(d, {
    "btnAdd.4dm": '''// 追加

var $e : Object
var $max : Real

$max:=ds.Persons.all().max("seqNo")
If ($max=Null)
	$max:=0
End if
$e:=ds.Persons.new()
$e.code:=String(CategoryEntity_maxCode(ds.Persons)+1)
$e.seqNo:=$max+1
$e.name:="新規担当者"
$e.createdAt:=Stamp_Now()
$e.createdBy:=Storage.auth.role
CategoryEntity_save($e; Storage.auth.role)
Form.persons:=ds.Persons.all().orderBy("seqNo asc")
''',
    "btnDelete.4dm": '''// 削除 — headers/revisions referencing this person keep their ID (0 = blank)

var $status : Object
var $h : Object
var $r : Object

If (Form.selected=Null)
	ALERT("担当者を選択してください。")
	return
End if
CONFIRM("担当者 "+Form.selected.name+" を削除しますか？\\n参照する作業標準書・改訂履歴の名前は空欄になります。")
If (Not(OK=1))
	return
End if
For each ($h; ds.SopHeaders.query("authorID = :1"; Form.selected.ID))
	$h.authorID:=0
	$h.save()
End for each
For each ($h; ds.SopHeaders.query("approverID = :1"; Form.selected.ID))
	$h.approverID:=0
	$h.save()
End for each
For each ($r; ds.Revisions.query("applicantID = :1"; Form.selected.ID))
	$r.applicantID:=0
	$r.save()
End for each
For each ($r; ds.Revisions.query("reviserID = :1"; Form.selected.ID))
	$r.reviserID:=0
	$r.save()
End for each
$status:=Form.selected.delete()
If (Not($status.success))
	ALERT("削除に失敗しました: "+$status.errors[0].message)
	return
End if
Form.selected:=Null
Form.persons:=ds.Persons.all().orderBy("seqNo asc")
''',
    "btnSave.4dm": '''// 保存

var $status : Object
var $e : Object

For each ($e; Form.persons)
	$status:=CategoryEntity_save($e; Storage.auth.role)
	If (Not($status.success))
		ALERT("保存に失敗しました: "+$status.errors[0].message)
		return
	End if
End for each
ALERT("保存しました。")
''',
    "btnBack.4dm": '''// 戻る

ACCEPT()
''',
})

# =========================================================================
# Settings (設定)
# =========================================================================
d = form("Settings", "設定", 500, 400, {
    **header("設定", 480),
    "lblAppName": label("lblAppName", "アプリ名", 20, 78, 90),
    "appNameInput": obj("appNameInput", type="input", dataSource="Form.appName",
                        dataSourceTypeHint="text", left=114, top=74, width=300, height=26,
                        multiline="no"),
    "lblLogo": label("lblLogo", "ロゴ", 20, 118, 90),
    "valLogo": value("valLogo", "Form.logoText", 114, 116, 300),
    "noteLogo": obj("noteLogo", type="text",
                    text="※ ロゴ画像は FileMaker コンテナに保存されており fmptools では取り出せないため、参照番号のみを引き継いでいます。",
                    left=20, top=150, width=440, height=40, fontSize=11, stroke="#78909C"),
    "btnSave": button("btnSave", "保存", 114, 260, 100),
    "btnBack": button("btnBack", "戻る", 230, 260, 80),
}, method='''// 設定 — form method

Case of
	: (FORM Event.code=On Load)
		Form.settings:=ds.AppSettings.all().first()
		If (Form.settings=Null)
			Form.settings:=ds.AppSettings.new()
		End if
		Form.appName:=Form.settings.appName
		Form.logoText:=Form.settings.logoRef
		If (Not(IsAdmin()))
			OBJECT SET ENTERABLE(*; "appNameInput"; False)
			OBJECT SET ENABLED(*; "btnSave"; False)
		End if
End case
''')
written.append(d)
write_methods(d, {
    "btnSave.4dm": '''// 保存

var $status : Object

Form.settings.appName:=Form.appName
If (Form.settings.fmId="")
	Form.settings.fmId:=Replace string(Generate UUID; "-"; "")
End if
If (Form.settings.createdAt="")
	Form.settings.createdAt:=Stamp_Now()
	Form.settings.createdBy:=Storage.auth.role
End if
Form.settings.modifiedAt:=Stamp_Now()
Form.settings.modifiedBy:=Storage.auth.role
$status:=Form.settings.save()
If (Not($status.success))
	ALERT("保存に失敗しました: "+$status.errors[0].message)
	return
End if
ALERT("保存しました。")
''',
    "btnBack.4dm": '''// 戻る

ACCEPT()
''',
})

# =========================================================================
# About
# =========================================================================
d = form("About", "About", 500, 460, {
    **header("About", 480),
    "titleLabel": obj("titleLabel", type="text", text="作業標準書管理", left=0, top=80,
                      width=480, height=36, fontSize=24, fontWeight="bold", textAlign="center"),
    "versionLabel": obj("versionLabel", type="text", text="4D port of the Claris sample app 0121",
                        left=0, top=124, width=480, height=20, fontSize=12, textAlign="center",
                        stroke="#546E7A"),
    "bodyLabel": obj("bodyLabel", type="text",
                     text="元のサンプル App は Claris International Inc. および株式会社ideetouch が\\n公開している「作業標準書管理」です。\\n\\nこのリポジトリはその 4D への移植であり、原作の承諾を示すものでは\\nありません。元の .fmp12 はリポジトリに含まれていません。\\n\\nアカウント:  admin / admin　　user / パスワードなし",
                     left=40, top=180, width=400, height=180, fontSize=12, textAlign="center"),
    "btnClose": obj("btnClose", type="button", text="閉じる", left=190, top=380, width=120,
                    height=36, events=["onClick"], method="ObjectMethods/btnClose.4dm"),
})
written.append(d)
write_methods(d, {
    "btnClose.4dm": '''// 閉じる

ACCEPT()
''',
})

print("wrote", len(written), "forms:", ", ".join(written))


# --- shared On Resize helper (see form()) ---
_helper = os.path.join(os.path.dirname(FORMS), "Methods", "UIResize_listForm.4dm")
os.remove(os.path.join(os.path.dirname(FORMS), "Methods", "UIResize_pageBg.4dm")) \
    if os.path.exists(os.path.join(os.path.dirname(FORMS), "Methods", "UIResize_pageBg.4dm")) else None
with open(_helper, "w") as _f:
    _f.write('''// Deterministic vertical layout for resizable list+footer forms.
// Called from the On Resize branch; idempotent with 4D's automatic
// sizingY grow/move (which applies on user drags but not on
// SET WINDOW RECT, and never applies to rectangles).
// $contentH derives from the window rect minus the 28pt macOS title bar.

#DECLARE($list : Text; $width : Integer; $listTop : Integer; $listGap : Integer; $gap : Integer; $spec : Text)

var $wl; $wt; $wr; $wb; $win; $contentH; $btnTop; $btnH; $ll; $lt; $lr; $lb : Integer
var $rows; $parts : Collection
var $row : Text

$win:=Current form window
GET WINDOW RECT($wl; $wt; $wr; $wb; $win)
$contentH:=$wb-$wt-28
$btnH:=32
$btnTop:=$contentH-$gap-$btnH
OBJECT SET COORDINATES(*; "pageBg"; 0; 0; $width; $contentH)
OBJECT GET COORDINATES(*; $list; $ll; $lt; $lr; $lb)
OBJECT SET COORDINATES(*; $list; $ll; $listTop; $lr; $btnTop-$listGap)
$rows:=Split string($spec; ";")
For each ($row; $rows)
	$parts:=Split string($row; ",")
	OBJECT SET COORDINATES(*; $parts[0]; Num($parts[1]); $btnTop; \
		Num($parts[1])+Num($parts[2]); $btnTop+$btnH)
End for each
''')

// 作業標準書 — form method

var $l; $m; $s : Object
var $quals : Collection
var $rq : Object

Case of
	: (FORM Event.code=On Load)
		Form.docNoText:=Form.header.docNo
		Form.titleText:=Form.header.title
		// 分類 大/中/小 names resolved from the codes
		$l:=ds.CategoryL.query("code = :1"; Form.header.lCode).first()
		$m:=ds.CategoryM.query("code = :1"; Form.header.mCode).first()
		$s:=ds.CategoryS.query("code = :1"; Form.header.sCode).first()
		Form.catText:=$l.name+" / "+$m.name+" / "+$s.name
		// Choose() evaluates every branch, so entity access on an unset FK
		// (get(0) is Null) must be kept out of the unselected branch
		Form.authorText:=""
		Form.approverText:="未承認"
		Form.approvedText:=""
		Form.createdText:=String(Form.header.createdDate; ISO date)
		If (Form.header.authorID#0)
			Form.authorText:=ds.Persons.get(Form.header.authorID).name
		End if
		If (Form.header.approverID#0)
			Form.approverText:=ds.Persons.get(Form.header.approverID).name
			Form.approvedText:=String(Form.header.approvedDate; ISO date)
		End if
		// 必要資格 names
		$quals:=New collection()
		For each ($rq; ds.RequiredQualifications.query("headerID = :1"; Form.header.ID))
			$quals.push(ds.Qualifications.get($rq.qualificationID).name)
		End for each
		Form.qualsText:=$quals.join("、")
		Form.details:=Form.header.details.orderBy("seqNo asc")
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

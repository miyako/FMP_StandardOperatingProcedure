// 作業標準書 — form method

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
	: (FORM Event.code=On Resize)
		UIResize_listForm("lbDetails"; 772; 212; 58; 20; "btnBack,20,80;btnSave,110,80;btnAddDetail,200,90;btnDeleteDetail,300,90;btnApply,390,80;btnHistory,480,80")
End case

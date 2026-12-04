// 改訂履歴 — form method

Case of
	: (FORM Event.code=On Load)
		Form.docNoText:=Form.header.docNo
		Form.titleText:=Form.header.title
		Form.revisions:=ds.Revisions.query("headerID = :1"; Form.header.ID).orderBy("revNo asc")
		If (Not(IsAdmin()))
			OBJECT SET ENABLED(*; "btnApprove"; False)
		End if
	: (FORM Event.code=On Resize)
		UIResize_listForm("lbRevisions"; 760; 104; 36; 20; "btnBack,20,80;btnApprove,110,80")
End case

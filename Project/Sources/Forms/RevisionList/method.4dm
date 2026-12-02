// 改訂履歴 — form method

Case of
	: (FORM Event.code=On Load)
		Form.docNoText:=Form.header.docNo
		Form.titleText:=Form.header.title
		Form.revisions:=ds.Revisions.query("headerID = :1"; Form.header.ID).orderBy("revNo asc")
		If (Not(IsAdmin()))
			OBJECT SET ENABLED(*; "btnApprove"; False)
		End if
End case

// 分類マスタ編集 — form method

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

// 作業標準書一覧 — form method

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

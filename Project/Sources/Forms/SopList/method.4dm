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
	: (FORM Event.code=On Resize)
		UIResize_listForm("lbSops"; 760; 136; 24; 20; "btnBack,20,80;btnSearch2,110,90;btnAdd,210,80;btnDetail,300,80;btnDelete,390,80;btnApply,480,80;btnHistory,570,80")
End case

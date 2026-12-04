// 担当者マスタ編集 — form method

Case of
	: (FORM Event.code=On Load)
		Form.persons:=ds.Persons.all().orderBy("seqNo asc")
		If (Not(IsAdmin()))
			OBJECT SET ENABLED(*; "btnAdd"; False)
			OBJECT SET ENABLED(*; "btnDelete"; False)
			OBJECT SET ENABLED(*; "btnSave"; False)
			OBJECT SET ENTERABLE(*; "colName"; False)
		End if
	: (FORM Event.code=On Resize)
		UIResize_listForm("lbPersons"; 480; 68; 12; 20; "btnAdd,20,90;btnDelete,120,90;btnSave,220,90;btnBack,320,80")
End case

// 改訂申請 — form method

Case of
	: (FORM Event.code=On Load)
		Form.docNoText:=Form.header.docNo
		Form.titleText:=Form.header.title
		Form.dropPerson:=New object("values"; ds.Persons.all().orderBy("seqNo asc").toCollection("name"); "index"; 0)
		Form.content:=""
		Form.reason:=""
End case

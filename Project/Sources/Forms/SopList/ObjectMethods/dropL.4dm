// 大分類 dropdown: repopulate the 中/小 dropdowns and refilter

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

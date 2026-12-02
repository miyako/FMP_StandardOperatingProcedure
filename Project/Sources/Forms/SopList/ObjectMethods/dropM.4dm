// 中分類 dropdown: repopulate the 小 dropdown and refilter

If (FORM Event.code=On Clicked)
	var $e : Object
	If (Form.dropM.index>0)
		$e:=ds.CategoryM.query("name = :1"; Form.dropM.currentValue).first()
		If ($e#Null)
			Form.dropS:=New object("values"; New collection("全て").concat(ds.CategoryS.query("mCode = :1"; $e.code).orderBy("code asc").toCollection("name")); "index"; 0)
		End if
	Else
		Form.dropS:=New object("values"; New collection("全て"); "index"; 0)
	End if
	SopList_applyFilter()
End if

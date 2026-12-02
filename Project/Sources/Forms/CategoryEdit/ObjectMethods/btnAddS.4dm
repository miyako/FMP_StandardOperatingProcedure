// 小分類 追加 — under the selected 中分類

var $e : Object

If (Form.selM=Null)
	ALERT("上位の中分類を選択してください。")
	return
End if
$e:=ds.CategoryS.new()
$e.fmId:=Replace string(Generate UUID; "-"; "")
$e.lCode:=Form.selM.lCode
$e.mCode:=Form.selM.code
$e.code:=String(CategoryEntity_maxCode(ds.CategoryS)+1)
$e.name:="新規分類"
$e.createdAt:=Stamp_Now()
$e.createdBy:=Storage.auth.role
CategoryEntity_save($e; Storage.auth.role)
Form.sList:=ds.CategoryS.all().orderBy("lCode asc, mCode asc, code asc")

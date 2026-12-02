// 中分類 追加 — under the selected 大分類

var $e : Object

If (Form.selL=Null)
	ALERT("上位の大分類を選択してください。")
	return
End if
$e:=ds.CategoryM.new()
$e.fmId:=Replace string(Generate UUID; "-"; "")
$e.lCode:=Form.selL.code
$e.code:=String(CategoryEntity_maxCode(ds.CategoryM)+1)
$e.name:="新規分類"
$e.createdAt:=Stamp_Now()
$e.createdBy:=Storage.auth.role
CategoryEntity_save($e; Storage.auth.role)
Form.mList:=ds.CategoryM.all().orderBy("lCode asc, code asc")

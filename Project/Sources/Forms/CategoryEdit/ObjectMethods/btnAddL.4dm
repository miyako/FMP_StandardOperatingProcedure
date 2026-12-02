// 大分類 追加

var $e : Object
var $max : Real

$max:=CategoryEntity_maxCode(ds.CategoryL)
$e:=ds.CategoryL.new()
$e.fmId:=Replace string(Generate UUID; "-"; "")
$e.code:=String($max+1)
$e.name:="新規分類"
$e.createdAt:=Stamp_Now()
$e.createdBy:=Storage.auth.role
CategoryEntity_save($e; Storage.auth.role)
Form.lList:=ds.CategoryL.all().orderBy("code asc")

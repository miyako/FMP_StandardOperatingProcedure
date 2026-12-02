// 追加

var $e : Object

$e:=ds.Qualifications.new()
$e.fmId:=Replace string(Generate UUID; "-"; "")
$e.code:=String(CategoryEntity_maxCode(ds.Qualifications)+1)
$e.name:="新規資格"
$e.createdAt:=Stamp_Now()
$e.createdBy:=Storage.auth.role
CategoryEntity_save($e; Storage.auth.role)
Form.quals:=ds.Qualifications.all().orderBy("code asc")

// 追加

var $e : Object
var $max : Real

$max:=ds.Persons.all().max("seqNo")
If ($max=Null)
	$max:=0
End if
$e:=ds.Persons.new()
$e.code:=String(CategoryEntity_maxCode(ds.Persons)+1)
$e.seqNo:=$max+1
$e.name:="新規担当者"
$e.createdAt:=Stamp_Now()
$e.createdBy:=Storage.auth.role
CategoryEntity_save($e; Storage.auth.role)
Form.persons:=ds.Persons.all().orderBy("seqNo asc")

// Saves a master-table entity (分類/資格/担当者) with audit stamps.
// Shared by the three master-edit forms.

#DECLARE($entity : Object; $by : Text) -> $status : Object

If ($entity.fmId="")
	$entity.fmId:=Replace string(Generate UUID; "-"; "")
End if
// unset text fields are Null on a new entity, "" after a JSON seed
If (($entity.createdAt=Null) | ($entity.createdAt=""))
	$entity.createdAt:=Stamp_Now()
	$entity.createdBy:=$by
End if
$entity.modifiedAt:=Stamp_Now()
$entity.modifiedBy:=$by
$status:=$entity.save()

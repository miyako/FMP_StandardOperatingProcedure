// SopHeaders entity class — computed column for the 作業標準書一覧 list box.

Class extends Entity

Function get appliedCount() -> $count : Integer
	// number of applied (改訂済) revisions of this SOP
	$count:=ds.Revisions.query("headerID = :1 and applied = :2"; This.ID; True).length

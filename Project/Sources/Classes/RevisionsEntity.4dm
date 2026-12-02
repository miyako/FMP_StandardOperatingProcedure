// Revisions entity class — computed columns for the 改訂履歴 list box.

Class extends Entity

Function get stateText() -> $text : Text
	// 申請中 while the application is pending, 改訂済 once approved
	If (This.applied)
		$text:="改訂済"
	Else
		$text:="申請中"
	End if

Function get reviserText() -> $text : Text
	// revisions approved by the admin account carry reviserID 0
	If (This.reviserID=0)
		$text:="admin"
	Else
		$text:=ds.Persons.get(This.reviserID).name
	End if

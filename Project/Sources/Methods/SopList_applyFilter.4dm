// Applies the current category/name filters to the 作業標準書一覧 form.
// Must run inside the SopList form (uses Form.dropL/dropM/dropS/searchText).
// Filter semantics follow the original: 全て means no filter at that level,
// and a 中/小 filter implies its parent codes.

var $sops : Object
var $l; $m; $s : Object
var $t : Text

$sops:=ds.SopHeaders.all()

If (Form.dropL.index>0)
	$l:=ds.CategoryL.query("name = :1"; Form.dropL.currentValue).first()
	$sops:=$sops.query("lCode = :1"; $l.code)
	If (Form.dropM.index>0)
		$m:=ds.CategoryM.query("name = :1 and lCode = :2"; Form.dropM.currentValue; $l.code).first()
		$sops:=$sops.query("mCode = :1"; $m.code)
		If (Form.dropS.index>0)
			$s:=ds.CategoryS.query("name = :1 and lCode = :2 and mCode = :3"; Form.dropS.currentValue; $l.code; $m.code).first()
			$sops:=$sops.query("sCode = :1"; $s.code)
		End if
	End if
End if

$t:=Form.searchText
If ($t#"")
	$sops:=$sops.query("title = :1"; "@"+$t+"@")
End if

Form.sops:=$sops.orderBy("seqNo asc")
Form.countText:=String(Form.sops.length)+"件"

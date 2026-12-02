// 追加 — create a new SOP header and open its detail

var $e : Object
var $max : Real

$max:=ds.SopHeaders.all().max("seqNo")
If ($max=Null)
	$max:=0
End if
$e:=ds.SopHeaders.new()
$e.seqNo:=$max+1
$e.fmId:=Generate UUID()
var $seq : Integer
$seq:=ds.SopHeaders.all().length+1
$e.fmNo:=String($max+1)
$e.docNo:=String(Year of(Current date)%100)+"-"+String($seq; "000")
$e.title:="新規作業標準書"
$e.createdDate:=Current date
$e.inUse:=True
OpenWindow("SopDetail"; $e.docNo+" "+$e.title; New object("header"; $e); True)
SopList_applyFilter()

// Highest numeric 分類/資格/担当者 code of a dataclass.
// The codes are stored as text (the original FileMaker ids), so a plain
// .max() would compare lexicographically ("9" > "27"); scan numerically.

#DECLARE($dataclass : Object) -> $max : Real

var $e : Object
var $n : Real

$max:=0
For each ($e; $dataclass.all())
	$n:=Num($e.code)
	If ($n>$max)
		$max:=$n
	End if
End for each

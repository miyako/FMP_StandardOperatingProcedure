// Deterministic vertical layout for resizable list+footer forms.
// Called from the On Resize branch; idempotent with 4D's automatic
// sizingY grow/move (which applies on user drags but not on
// SET WINDOW RECT, and never applies to rectangles).
// $contentH derives from the window rect minus the 28pt macOS title bar.

#DECLARE($list : Text; $width : Integer; $listTop : Integer; $listGap : Integer; $gap : Integer; $spec : Text)

var $wl; $wt; $wr; $wb; $win; $contentH; $btnTop; $btnH; $ll; $lt; $lr; $lb : Integer
var $rows; $parts : Collection
var $row : Text

$win:=Current form window
GET WINDOW RECT($wl; $wt; $wr; $wb; $win)
$contentH:=$wb-$wt-28
$btnH:=32
$btnTop:=$contentH-$gap-$btnH
OBJECT SET COORDINATES(*; "pageBg"; 0; 0; $width; $contentH)
OBJECT GET COORDINATES(*; $list; $ll; $lt; $lr; $lb)
OBJECT SET COORDINATES(*; $list; $ll; $listTop; $lr; $btnTop-$listGap)
$rows:=Split string($spec; ";")
For each ($row; $rows)
	$parts:=Split string($row; ",")
	OBJECT SET COORDINATES(*; $parts[0]; Num($parts[1]); $btnTop; 		Num($parts[1])+Num($parts[2]); $btnTop+$btnH)
End for each

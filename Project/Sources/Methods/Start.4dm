// FMP_StandardOperatingProcedure — 作業標準書管理 (4D port of Claris sample app 0121)
// Startup entry point. See the 4dstartup skill for the pattern.

#DECLARE($params : Object)

var $window; $left; $top; $right; $bottom : Integer

If (Count parameters=0)
	// always hop to the application process first
	CALL WORKER(1; Current method name; {})
	return
End if

// worker 1 from here on: already open? bring it to the front instead of opening a duplicate.
// The login window is titled ログイン and the menu hub 作業標準書管理; either one
// means the app is already running in this process.
ARRAY LONGINT($windows; 0)
WINDOW LIST($windows)
var $i : Integer
var $openTitle : Text
For ($i; 1; Size of array($windows))
	$window:=$windows{$i}
	$openTitle:=Get window title($window)
	If (Window process($window)=Current process) && (($openTitle="ログイン") | ($openTitle="作業標準書管理"))
		GET WINDOW RECT($left; $top; $right; $bottom; $window)
		SET WINDOW RECT($left; $top; $right; $bottom; $window)
		return
	End if
End for

// first launch: seed the sample data from the original FileMaker dump
SeedData(True)

SET MENU BAR(1)
// ログインはモーダルで: btnLogin が ACCEPT すると OK=1 で戻る。
// ログインウィンドウのタイトルは ログイン — Menu ハブ（作業標準書管理）と
// OpenWindow のタイトル照合が衝突しないように別のタイトルにする。
$window:=Open form window("Login"; Plain form window; Horizontally centered; Vertically centered)
SET WINDOW TITLE("ログイン"; $window)
DIALOG("Login"; $params)
CLOSE WINDOW($window)  // DIALOG の終了だけでは Open form window のウィンドウは残る

If (OK=1)
	// hub pattern: the menu opens non-modally at startup-method level,
	// where it is not tied to the (already closed) login dialog
	OpenWindow("Menu"; "作業標準書管理"; New object("role"; Storage.auth.role); False)
Else
	// login window closed without logging in
	QUIT 4D
End if

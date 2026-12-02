// Timestamp for the 作成情報タイムスタンプ / 修正情報タイムスタンプ
// provenance columns of the original FileMaker dump (kept as text).

#DECLARE -> $stamp : Text

$stamp:=String(Current date; ISO date)+" "+String(Current time; HH MM SS)

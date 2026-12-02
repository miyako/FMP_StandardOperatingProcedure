// Login gate for the port, mirroring the original FileMaker accounts:
//   admin / admin  -> administrator (manages the masters, approves revisions)
//   user  / (none) -> operator (browses the SOPs, applies for revisions)
// The credentials are hardcoded sample-app values, not real authentication;
// the role is published on Storage for the whole UI process to read.

#DECLARE($account : Text; $password : Text) -> $result : Boolean

var $role : Text

Case of
	: (($account="admin") && ($password="admin"))
		$role:="admin"
	: (($account="user") && ($password=""))
		$role:="user"
	Else
		return False
End case

// Storage properties must be shared objects/collections (error -10727
// otherwise), so the role lives in a shared object.
Use (Storage)
	Storage.auth:=New shared object("role"; $role)
End use

$result:=True

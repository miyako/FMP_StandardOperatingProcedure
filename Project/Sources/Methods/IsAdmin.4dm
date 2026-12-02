// True while the logged-in account is the administrator (admin/admin in the
// original FileMaker sample). Gates the master-editing and approval actions.

#DECLARE -> $isAdmin : Boolean

$isAdmin:=(Storage.auth.role="admin")

Set objShell = CreateObject("WScript.Shell")
objShell.Run "pythonw """ & CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName) & "\blocker.pyw""", 0, False
Set objShell = Nothing

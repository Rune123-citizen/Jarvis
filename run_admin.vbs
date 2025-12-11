Set shell = CreateObject("WScript.Shell")
shell.CurrentDirectory = "C:\Users\trnar\jarvis"
shell.Run """C:\Users\trnar\jarvis\.venv\Scripts\pythonw.exe"" ""C:\Users\trnar\jarvis\main.py""", 0, False

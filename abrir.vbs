' Script VB para abrir a Loja Lerru Paris
' Clique 2x para executar (sem mostrar terminal)

Dim objShell, pastaAtual, caminhoIndex

Set objShell = CreateObject("WScript.Shell")
pastaAtual = objShell.CurrentDirectory

caminhoIndex = pastaAtual & "\index.html"

' Verifica se arquivo existe
If CreateObject("Scripting.FileSystemObject").FileExists(caminhoIndex) Then
    ' Abre no navegador padrão
    objShell.Run caminhoIndex
Else
    ' Mostra erro se arquivo não encontrado
    MsgBox "Erro: arquivo index.html não encontrado!", vbCritical, "Loja Lerru Paris"
End If

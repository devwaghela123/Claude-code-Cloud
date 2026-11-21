Attribute VB_Name = "SaveAllAsCDR"
' Turns every PDF in one folder into a native CorelDRAW .cdr file, saved next to it.
' How to run it (once):
'   CorelDRAW > Tools > Scripts > Script Editor (or Alt+F11) > File > Import File... > pick this .bas
'   then put the cursor inside SaveAllAsCDR and press F5. Paste the folder path when asked.
' Written for CorelDRAW 2017 and later. Not tested here (no CorelDRAW in this environment):
' if it stops, open the PDF with File > Open and use File > Save As > CDR instead.
Option Explicit

Sub SaveAllAsCDR()
    Dim folder As String, f As String, d As Document, s As ShapeRange, n As Long
    folder = InputBox("Folder holding the PDF files, for example:" & vbCr & _
                      "C:\Logos\JIVO\01_PDF_CMYK_open_in_CorelDRAW\", "Save all as CDR")
    If folder = "" Then Exit Sub
    If Right(folder, 1) <> "\" Then folder = folder & "\"
    f = Dir(folder & "*.pdf")
    Do While f <> ""
        Set d = CreateDocument
        d.Unit = cdrMillimeter
        d.ActiveLayer.Import folder & f
        Set s = d.ActiveSelectionRange
        If s.Count > 0 Then
            d.ActivePage.SetSize s.SizeWidth, s.SizeHeight
            s.AlignToPageCenter cdrAlignHCenter + cdrAlignVCenter
        End If
        d.SaveAs folder & Left(f, Len(f) - 4) & ".cdr"
        d.Close
        n = n + 1
        f = Dir()
    Loop
    MsgBox n & " CDR files saved in " & folder, vbInformation, "Save all as CDR"
End Sub

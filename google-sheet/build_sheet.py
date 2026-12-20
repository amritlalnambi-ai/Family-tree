from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule
F='Arial'
wb=Workbook(); ws=wb.active; ws.title='Family members'
green=PatternFill('solid',fgColor='173F30'); yel=PatternFill('solid',fgColor='FFF4D6')
thin=Side(style='thin',color='C9D6CE')
ws['A1']='Kidav and Kidakkal family tree'; ws['A1'].font=Font(name=F,bold=True,size=16,color='173F30')
ws['A2']='Fill one row per person. Yellow columns are required. Pick Generation, Gender, Child of and Blood group from the dropdowns. Row 4 is an example: replace it or delete it.'
ws['A2'].font=Font(name=F,italic=True,size=10,color='5A6B63')
H=['Generation','Name','Gender','Husband / Wife','Spouse profession','Child of (father or mother)','Year of birth','Date of death','Profession','Present location','Permanent location','Blood group','Phone','Photo','Notes','Added by']
W=[12,26,10,24,20,28,13,14,20,20,22,12,16,14,30,16]
for i,(h,w) in enumerate(zip(H,W),1):
    c=ws.cell(3,i,h); c.font=Font(name=F,bold=True,color='FFFFFF'); c.fill=green
    c.alignment=Alignment(wrap_text=True,vertical='center'); c.border=Border(bottom=thin)
    ws.column_dimensions[c.column_letter].width=w
ws.row_dimensions[3].height=32
ex=[1,'Example: Raman Nair','Male','Lakshmi Amma','Teacher','',1932,'2010','Farmer','Kozhikode','Kidakkal tharavad, Kozhikode','O+','9876543210','','Example row, replace with real details','Your name']
for i,v in enumerate(ex,1):
    c=ws.cell(4,i,v); c.font=Font(name=F,italic=True,color='7A8A82')
ws['M4'].number_format='@'
LAST=500
for col in ('A','B','C','F'):
    for r in range(4,LAST+1): pass
for r in range(4,LAST+1):
    ws.cell(r,13).number_format='@'
for col in ('A','B','C','F'):
    ws[f'{col}3'].fill=PatternFill('solid',fgColor='C9861A')
def dv(formula,rng,prompt):
    d=DataValidation(type='list',formula1=formula,allow_blank=True,showErrorMessage=False,showInputMessage=True,promptTitle='',prompt=prompt)
    ws.add_data_validation(d); d.add(rng)
dv('"1,2,3,4,5"',f'A4:A{LAST}','1 = eldest generation, 5 = youngest')
dv('"Male,Female"',f'C4:C{LAST}','Male or Female')
dv(f'=$B$4:$B${LAST}',f'F4:F{LAST}','Pick the father or mother from the names already entered. Leave blank for generation 1.')
dv('"A+,A-,B+,B-,AB+,AB-,O+,O-"',f'L4:L{LAST}','Blood group')
ws.freeze_panes='C4'
ws.auto_filter.ref=f'A3:P{LAST}'
cols={1:'1F6B4D',2:'2F8A63',3:'C9861A',4:'B4533C',5:'6B5BB0'}
for g,colr in cols.items():
    ws.conditional_formatting.add(f'A4:A{LAST}',FormulaRule(formula=[f'$A4={g}'],fill=PatternFill('solid',fgColor=colr,bgColor=colr),font=Font(color='FFFFFF',bold=True)))

s=wb.create_sheet('Summary')
s['A1']='Family summary'; s['A1'].font=Font(name=F,bold=True,size=14,color='173F30')
s['A2']='Counts update by themselves from the Family members tab.'; s['A2'].font=Font(name=F,italic=True,size=10,color='5A6B63')
hdr=['Generation','People','Couples']
for i,h in enumerate(hdr,1):
    c=s.cell(4,i,h); c.font=Font(name=F,bold=True,color='FFFFFF'); c.fill=green
R="'Family members'"
for g in range(1,6):
    r=4+g
    s.cell(r,1,f'Generation {g}').font=Font(name=F)
    s.cell(r,4,g)  # helper hidden key
    s.cell(r,2,f'=COUNTIFS({R}!$A$4:$A${LAST},$D{r},{R}!$B$4:$B${LAST},"<>")').font=Font(name=F)
    s.cell(r,3,f'=COUNTIFS({R}!$A$4:$A${LAST},$D{r},{R}!$D$4:$D${LAST},"<>")').font=Font(name=F)
s['A10']='Total'; s['A10'].font=Font(name=F,bold=True)
s['B10']='=SUM(B5:B9)'; s['C10']='=SUM(C5:C9)'
for c in ('B10','C10'): s[c].font=Font(name=F,bold=True)
s['D4']='Gen no.'; s['D4'].font=Font(name=F,bold=True,color='FFFFFF'); s['D4'].fill=green
s.cell(12,1,'Blood group').font=Font(name=F,bold=True,color='FFFFFF'); s['A12'].fill=green
s.cell(12,2,'People').font=Font(name=F,bold=True,color='FFFFFF'); s['B12'].fill=green
for i,b in enumerate(['A+','A-','B+','B-','AB+','AB-','O+','O-']):
    r=13+i; s.cell(r,1,b).font=Font(name=F)
    s.cell(r,2,f'=COUNTIF({R}!$L$4:$L${LAST},$A{r})').font=Font(name=F)
s['A22']='The example row on the Family members tab is counted until it is deleted.'; s['A22'].font=Font(name=F,italic=True,size=10,color='5A6B63')
s.column_dimensions['A'].width=18; s.column_dimensions['B'].width=10; s.column_dimensions['C'].width=10; s.column_dimensions['D'].width=9

h=wb.create_sheet('How to fill')
lines=['How to add your family',
'1. Start with the eldest ancestor in generation 1. Leave "Child of" blank for them.',
'2. Add each child on a new row with Generation 2, and pick the parent in "Child of".',
'3. Grandchildren are generation 3, great-grandchildren 4, great-great-grandchildren 5.',
'4. Write the husband or wife in the same row as the family member, with their profession.',
'5. Present location is where the person lives now. Permanent location is the native place or tharavad.',
'6. Photo: tap the Photo cell, then Insert > Image > Image in cell (on a computer), or paste a Google Photos link.',
'7. Write your own name in "Added by" so others know who to ask.',
'8. Do not delete or rename the column headings in row 3.']
for i,t in enumerate(lines,1):
    c=h.cell(i,1,t); c.font=Font(name=F,bold=(i==1),size=14 if i==1 else 11)
h.column_dimensions['A'].width=110
wb.save('Kidav and Kidakkal family tree.xlsx')

"""v17 = v16 with the author's thesis advisor added as the second author.

After the 25 Nov 2026 reply the author realised the advisor had been left off. The editor
allowed the change on 2 Dec 2026, limited to the authors' names and affiliations, with no
further author changes after this one. Both authors share one affiliation (ภาควิชาเทคโนโลยี
วิศวกรรมเครื่องกล วิทยาลัยเทคโนโลยีอุตสาหกรรม มจพ.), so there is one affiliation line and no
superscript numbers. Per the template, names carry no academic title.

  * Thai author line: "ธีรโชติ เมืองจำนงค์* และชานินทร์ จูฉิม"
  * English author line: "Teerachot Mueangchamnong* and Chanin Joochim"
  * Thai citation box (Choice + Fallback copies): "ธีรโชติ เมืองจำนงค์ และชานินทร์ จูฉิม. (25xx)."
  * English citation box (both copies): "Mueangchamnong, T., & Joochim, C. (20xx)." (APA, as the references)
  * running footers 1 and 2: "ธีรโชติ เมืองจำนงค์ และชานินทร์ จูฉิม, “...”"
  * CRediT statement: "เพียงผู้เดียว" goes (it is no longer true) and one sentence gives the
    advisor's roles, as the author chose: co-conceptualisation, advice and supervision.
    The author asked to tell the editor about this paragraph in the reply.

The corresponding author (*) stays the first author. Nothing else changes.

It writes two files: OUT_HIGHLIGHTED marks the additions in cyan; OUT is the same without
the highlights (the file to send).

usage: python paper/make-v17.py V16.docx OUT.docx OUT_HIGHLIGHTED.docx
"""
import re
import sys
import zipfile

src, dst, dst_hl = sys.argv[1:4]
zin = zipfile.ZipFile(src)
infos = zin.infolist()
parts = {i.filename: zin.read(i.filename).decode('utf8') if i.filename.endswith('.xml') else zin.read(i.filename)
         for i in infos}

CYAN = '<w:highlight w:val="cyan"/>'
TH2 = 'ชานินทร์ จูฉิม'
EN2 = 'Chanin Joochim'
CREDIT2 = ' %s ร่วมวางแนวคิดการวิจัย ให้คำปรึกษา และควบคุมงานวิจัย' % TH2


def cyan(rpr):
    """Cyan in a run's rPr, at its schema place (after sz/szCs, before u/vertAlign/rtl/cs/lang)."""
    for anchor in ('<w:u ', '<w:vertAlign', '<w:rtl', '<w:cs/>', '<w:lang', '</w:rPr>'):
        if anchor in rpr:
            return rpr.replace(anchor, CYAN + anchor, 1)


def new_run(rpr, t):
    return '<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>' % (cyan(rpr), t)


def add_after(xml, run_re, t, count):
    """Insert a cyan run with text t after every run matching run_re (same rPr as that run)."""
    n = 0

    def rep(m):
        nonlocal n
        n += 1
        return m.group(0) + new_run(m.group(1), t)
    xml = re.sub(run_re, rep, xml)
    if n != count:
        sys.exit('%d matches (expected %d) for %s' % (n, count, run_re[:80]))
    return xml


doc = parts['word/document.xml']
# author lines: after the superscript * run that follows the first author's name
doc = add_after(doc, r'<w:r>(<w:rPr><w:cs/></w:rPr>)<w:t>ธีรโชติ เมืองจำนงค์</w:t></w:r>'
                     r'<w:r><w:rPr><w:vertAlign w:val="superscript"/></w:rPr><w:t>\*</w:t></w:r>',
                ' และ' + TH2, 1)
doc = add_after(doc, r'<w:r>(<w:rPr></w:rPr>)<w:t>Teerachot Mueangchamnong</w:t></w:r>'
                     r'<w:r><w:rPr><w:vertAlign w:val="superscript"/></w:rPr><w:t>\*</w:t></w:r>',
                ' and ' + EN2, 1)
# the author lines' inserted runs take their rPr from the name run (group 1), so the superscript is not copied
# citation boxes (the mc:Choice text box and its VML Fallback copy)
doc = add_after(doc, r'<w:r>(<w:rPr><w:rFonts w:eastAsia="Times New Roman"/><w:color w:val="000000"/>'
                     r'<w:sz w:val="24"/><w:szCs w:val="24"/><w:cs/></w:rPr>)<w:t>ธีรโชติ เมืองจำนงค์</w:t></w:r>',
                ' และ' + TH2, 2)
doc = add_after(doc, r'<w:r>(<w:rPr><w:rFonts w:eastAsia="Times New Roman"/><w:color w:val="000000"/>'
                     r'<w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>)<w:t>Mueangchamnong, T\.</w:t></w:r>',
                ', &amp; Joochim, C.', 2)
# CRediT: drop "เพียงผู้เดียว", append the advisor's roles at the end of the paragraph
old = ' เป็นผู้ดำเนินงานวิจัยนี้เพียงผู้เดียว ได้แก่ '
if doc.count(old) != 1:
    sys.exit('CRediT anchor')
doc = doc.replace(old, ' เป็นผู้ดำเนินงานวิจัยนี้ ได้แก่ ')
i = doc.find(' เป็นผู้ดำเนินงานวิจัยนี้ ได้แก่ ')
end = doc.find('</w:p>', i)
if not doc[:end].endswith('ตรวจสอบผล และเขียนบทความ</w:t></w:r>'):
    sys.exit('CRediT paragraph end')
doc = doc[:end] + new_run('<w:rPr><w:cs/></w:rPr>', CREDIT2) + doc[end:]
parts['word/document.xml'] = doc

for f in ('word/footer1.xml', 'word/footer2.xml'):
    parts[f] = add_after(parts[f], r'<w:r>(<w:rPr><w:i/><w:iCs/><w:sz w:val="24"/><w:szCs w:val="24"/><w:cs/></w:rPr>)'
                                   r'<w:t>ธีรโชติ เมืองจำนงค์</w:t></w:r>', ' และ' + TH2, 1)


def write(path, strip):
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as z:
        for i in infos:
            data = parts[i.filename]
            if isinstance(data, str):
                if strip:
                    data = data.replace(CYAN, '')
                data = data.encode('utf8')
            z.writestr(i, data)
    print('wrote', path)


write(dst_hl, strip=False)
write(dst, strip=True)

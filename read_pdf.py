import fitz

doc = fitz.open("zakon.pdf")

text = ""
for page in doc:
    text += page.get_text() + "\n"

with open("zakon.txt", "w", encoding="utf-8") as f:
    f.write(text)

print("Страниц:", len(doc))
print("Символов:", len(text))
print("Слов «Статья»:", text.count("Статья"))
print("---")
print(text[:1500])
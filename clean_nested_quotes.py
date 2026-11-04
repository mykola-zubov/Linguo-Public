import os
import re
from lxml import etree as ET

from app.config import NS
from app.tei_helpers import tei_to_markdown, markdown_to_tei

XML_FILE = os.path.join(os.path.dirname(__file__), 'dictionary_base.xml')

def strip_outer_guillemets(text):
    if not text:
        return text

    # Регулярний вираз знаходить «‘текст’» або «'текст'» і перетворює на чисте ‘текст’
    # Враховує як символи ‘...’, так і їхні прямі еквіваленти '...'
    cleaned = re.sub(r'«[‘\']([^»]+?)[’\']»', r'‘\1’', text)
    
    # Також виправляє можливі перевернуті варіанти: ‘«текст»’ -> ‘текст’
    cleaned = re.sub(r'[‘\']«([^»]+?)»[’\']', r'‘\1’', cleaned)
    
    return cleaned

def run():
    print(f"📖 Завантаження бази {XML_FILE}...")
    parser = ET.XMLParser(remove_blank_text=False)
    tree = ET.parse(XML_FILE, parser)
    root = tree.getroot()

    updated_count = 0

    # Проходимо по всіх нотатках і коментарях (де ви пишете етимологічний текст)
    for note in root.findall(".//tei:note", NS):
        # 1. Якщо всередині параграфи <p>
        paragraphs = note.findall("tei:p", NS)
        if paragraphs:
            for p in paragraphs:
                raw_md = tei_to_markdown(p)
                new_md = strip_outer_guillemets(raw_md)
                if new_md != raw_md:
                    markdown_to_tei(new_md, p)
                    updated_count += 1
        else:
            # 2. Якщо прямий текст
            raw_md = tei_to_markdown(note)
            new_md = strip_outer_guillemets(raw_md)
            if new_md != raw_md:
                markdown_to_tei(new_md, note)
                updated_count += 1

    print(f"💾 Оновлено блоків із вкладеними лапками: {updated_count}")
    tree.write(XML_FILE, pretty_print=True, encoding="utf-8", xml_declaration=True)
    print("✅ Очищення успішно завершено!")

if __name__ == '__main__':
    run()
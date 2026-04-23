import re
from langchain_core.documents import Document

class LegalPrecisionSplitter:
    def __init__(self):
        # Regex yang tahan terhadap spasi berantakan dari ekstraksi PDF
        self.article_pattern = r'(?i)\n\s*(Pasal\s+\d+)\s*\n'

    def split_legal_text(self, text):
        # Normalisasi baris baru
        text = "\n" + text.replace('\r\n', '\n') + "\n"
        parts = re.split(self.article_pattern, text)
        
        processed_docs = []
        
        # Iterasi mulai dari index 1 karena index 0 adalah teks sebelum Pasal 1
        for i in range(1, len(parts), 2):
            header = parts[i].strip()
            content = parts[i+1].strip() if i+1 < len(parts) else ""
            
            # Ekstrak nomor pasal untuk metadata
            match = re.search(r'\d+', header)
            article_num = int(match.group()) if match else 0
            
            # Filter pasal yang terlalu pendek/kosong karena error PDF
            if len(content) > 10:
                processed_docs.append(Document(
                    page_content=f"{header}\n{content}",
                    metadata={
                        "article": article_num,
                        "section": "batang_tubuh"
                    }
                ))
                
        return processed_docs
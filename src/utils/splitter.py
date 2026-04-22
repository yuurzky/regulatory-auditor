import re
from langchain.schema import Document

class LegalPrecisionSplitter:
    def __init__(self):
        # Pattern untuk mendeteksi Pasal (case insensitive)
        self.article_pattern = r'(?i)(Pasal\s+\d+)'
        # Pattern untuk mendeteksi Ayat contoh: (1), (2), dst.
        self.clause_pattern = r'\n\s*(\(\d+\))' 

    def split_legal_text(self, text):
        articles = re.split(self.article_pattern, text)
        processed_docs = []
        
        # Iterasi melompati hasil split (header, content, header, content...)
        for i in range(1, len(articles), 2):
            header = articles[i].strip()
            content = articles[i+1] if i+1 < len(articles) else ""
            article_num = re.search(r'\d+', header).group()
            
            # Split konten pasal menjadi ayat-ayat
            clauses = re.split(self.clause_pattern, content)
            
            if len(clauses) > 1:
                # Jika ada ayat, gabungkan nomor ayat dengan teksnya
                for j in range(1, len(clauses), 2):
                    clause_num = clauses[j].strip()
                    clause_text = clauses[j+1].strip() if j+1 < len(clauses) else ""
                    full_text = f"{header} {clause_num}\n{clause_text}"
                    
                    processed_docs.append(Document(
                        page_content=full_text,
                        metadata={
                            "article": int(article_num),
                            "clause": clause_num,
                            "type": "clause_level"
                        }
                    ))
            else:
                # Jika pasal tidak memiliki ayat (hanya satu paragraf)
                processed_docs.append(Document(
                    page_content=f"{header}\n{content.strip()}",
                    metadata={"article": int(article_num), "type": "article_level"}
                ))
        return processed_docs
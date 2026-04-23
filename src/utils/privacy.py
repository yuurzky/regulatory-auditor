from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

class PrivacyGuard:
    def __init__(self):
        # Gunakan threshold yang lebih tinggi agar kata bahasa Indonesia biasa tidak disensor
        self.analyzer = AnalyzerEngine()
        self.anonymizer = AnonymizerEngine()

    def redact(self, text: str) -> str:
        # Hanya cari entitas yang spesifik (Email, Nomor Telepon, URL, NIK/ID)
        # Jangan gunakan 'PERSON' untuk sementara jika menggunakan NLP 'en' pada teks ID
        entities_to_find = ["EMAIL_ADDRESS", "PHONE_NUMBER", "IP_ADDRESS"]
        
        results = self.analyzer.analyze(
            text=text, 
            entities=entities_to_find, 
            language='en', 
            score_threshold=0.6 # Tingkatkan ambang batas keyakinan
        )

        anonymized_result = self.anonymizer.anonymize(
            text=text,
            analyzer_results=results,
            operators={
                "EMAIL_ADDRESS": OperatorConfig("mask", {"chars_to_mask": 10, "masking_char": "*", "from_end": True}),
                "PHONE_NUMBER": OperatorConfig("replace", {"new_value": "[NO_HP_DISAMARKAN]"}),
            }
        )
        return anonymized_result.text

privacy_tool = PrivacyGuard()
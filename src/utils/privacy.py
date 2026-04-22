from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig

class PrivacyGuard:
    def __init__(self):
        self.analyzer = AnalyzerEngine()
        self.anonymizer = AnonymizerEngine()

    def redact(self, text: str) -> str:
        # 1. Analisis teks untuk mencari entitas sensitif (Nama, Lokasi, Email, dll)
        # Untuk Bahasa Indonesia, kita bisa menambahkan entitas kustom di sini
        results = self.analyzer.analyze(text=text, entities=[], language='en')

        # 2. Lakukan anonimisasi (Ganti dengan placeholder seperti <PERSON>, <LOCATION>)
        anonymized_result = self.anonymizer.anonymize(
            text=text,
            analyzer_results=results,
            operators={
                "PERSON": OperatorConfig("replace", {"new_value": "[NAMA_DISAMARKAN]"}),
                "LOCATION": OperatorConfig("replace", {"new_value": "[LOKASI_DISAMARKAN]"}),
                "EMAIL_ADDRESS": OperatorConfig("mask", {"chars_to_mask": 10, "masking_char": "*", "from_end": True}),
            }
        )
        return anonymized_result.text

privacy_tool = PrivacyGuard()
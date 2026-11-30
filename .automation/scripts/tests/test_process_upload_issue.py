"""process_upload_issue PDF 링크 추출 테스트 (표준 라이브러리 unittest)."""
import importlib.util
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "process_upload_issue", SCRIPTS / "process_upload_issue.py"
)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

URL = "https://github.com/user-attachments/files/35615050/RDS_._._._._._.pdf"


class TestExtractPdfUrl(unittest.TestCase):
    def test_escaped_brackets_in_link_text(self):
        # 이슈 #73: GitHub이 파일 이름의 대괄호를 \[ \]로 이스케이프한다
        text = (
            r"[\[발표자료\]RDS_쓰면서_이_지표_모르면_언젠가_터집니다(새로이).pdf]"
            f"({URL})"
        )
        self.assertEqual(m.extract_pdf_url(text), URL)

    def test_issue_body_with_escaped_brackets(self):
        body = (
            "### 주차\n\n26\n\n### PDF 파일\n\n"
            r"[\[발표자료\]RDS(새로이).pdf]"
            f"({URL})"
        )
        self.assertEqual(m.extract_pdf_url(m.parse_issue_body(body)["PDF 파일"]), URL)

    def test_plain_name(self):
        url = "https://github.com/user-attachments/files/123/slides.pdf"
        self.assertEqual(m.extract_pdf_url(f"[slides.pdf]({url})"), url)

    def test_plain_name_uppercase_extension(self):
        url = "https://github.com/user-attachments/files/123/abc"
        self.assertEqual(m.extract_pdf_url(f"[발표 자료.PDF]({url})"), url)

    def test_unescaped_brackets_in_link_text(self):
        url = "https://github.com/user-attachments/files/123/abc"
        self.assertEqual(m.extract_pdf_url(f"[[발표자료]제목(발표자).pdf]({url})"), url)

    def test_url_ending_with_pdf(self):
        url = "https://github.com/user-attachments/files/123/a.pdf"
        self.assertEqual(m.extract_pdf_url(f"[발표자료]({url})"), url)

    def test_skips_non_pdf_links(self):
        url = "https://github.com/user-attachments/files/123/a.pdf"
        text = f"[영상](https://youtu.be/x) 그리고 [a.pdf]({url})"
        self.assertEqual(m.extract_pdf_url(text), url)

    def test_no_link(self):
        self.assertIsNone(m.extract_pdf_url("발표자료.pdf"))
        self.assertIsNone(m.extract_pdf_url("_No response_"))
        self.assertIsNone(m.extract_pdf_url(""))

    def test_non_pdf_link_only(self):
        self.assertIsNone(
            m.extract_pdf_url("[image.png](https://github.com/user-attachments/assets/1)")
        )


if __name__ == "__main__":
    unittest.main()

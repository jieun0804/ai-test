"""문의 폼(`/contact-us/`)의 기능 중심 테스트 (지킬 기능 F22 ~ F24). 번호는 TEST/KEEP.md 와 같다."""

from django.core import mail

from TEST.pages import body_of
from TEST.seed import BakeryTestCase

VALID = {"subject": "Great bread", "your_name": "Kim", "your_email": "kim@example.com",
         "purpose": "Feedback", "body": "The bagel was great."}


class ContactTests(BakeryTestCase):
    # F22 문의 화면에 안내 글과 입력 칸(Subject · Your Name · Your Email · Purpose · Body)이 보인다
    def test_f22_contact_form_shows_fields(self):
        response = self.client.get("/contact-us/")
        self.assertEqual(response.status_code, 200)
        text = body_of(response)
        self.assertIn("We'd love to hear from you!", text)
        for label in ("Subject *", "Your Name *", "Your Email *", "Purpose *", "Body *"):
            self.assertIn(label, text, f"문의 폼에 「{label}」 칸이 없다")
        for choice in ("Comment", "Question", "Feedback"):
            self.assertIn(choice, text, f"Purpose 선택지 「{choice}」가 없다")

    # F23 올바르게 보내면 감사 글이 보이고, 문의 내용이 메일 한 통으로 나간다
    def test_f23_valid_submission_thanks_and_sends_mail(self):
        response = self.client.post("/contact-us/", VALID)
        self.assertEqual(response.status_code, 200)
        self.assertIn("Thanks! We've received your message", body_of(response))
        self.assertEqual(len(mail.outbox), 1, f"나간 메일 {len(mail.outbox)}통(기대 1통)")
        message = mail.outbox[0]
        for expected in ("Subject: Great bread", "Your Name: Kim", "Your Email: kim@example.com",
                         "Purpose: Feedback", "Body: The bagel was great."):
            self.assertIn(expected, message.body, f"메일 본문에 「{expected}」가 없다")

    # F24 빠진 필수 칸이 있으면 감사 글 없이 폼이 다시 나오고 메일은 나가지 않는다(오류 글은 Subject 칸 것만 보인다)
    def test_f24_missing_required_field_shows_form_again_and_sends_nothing(self):
        for missing in ("subject", "your_name", "your_email", "body"):
            with self.subTest(missing=missing):
                data = {key: value for key, value in VALID.items() if key != missing}
                text = body_of(self.client.post("/contact-us/", data))
                self.assertNotIn("Thanks!", text, f"{missing} 없이 보냈는데 감사 글이 나왔다")
                self.assertIn("Your Email *", text, f"{missing} 없이 보냈는데 폼이 다시 나오지 않는다")
                if missing == "subject":
                    self.assertIn("This field is required.", text, "Subject 없이 보냈는데 오류 글이 없다")
        self.assertEqual(len(mail.outbox), 0, f"빠진 칸이 있는데 메일 {len(mail.outbox)}통이 나갔다")

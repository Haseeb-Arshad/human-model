"""Tests for page boundaries and coverage in PDF passage selection."""
import unittest

from pdf_retrieval_v3 import select_passages


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.index = {
            "pages": 6,
            "empty_pages": [4],
            "chunks": [
                {"page": page, "text": f"Page {page} project plan and milestone details."}
                for page in (1, 2, 3, 5, 6)
            ],
        }

    def test_current_page_request_overrides_old_page(self):
        excerpts = select_passages(self.index, "Earlier page 2; now page 5",
                                   current_question="What is on page 5?")
        self.assertEqual({item["page"] for item in excerpts}, {5})

    def test_requested_pages_are_both_represented(self):
        excerpts = select_passages(self.index, "Compare pages 2 and 5")
        self.assertEqual({item["page"] for item in excerpts}, {2, 5})

    def test_broad_summary_samples_distant_pages(self):
        excerpts = select_passages(self.index, "Summarize the whole document")
        pages = [item["page"] for item in excerpts]
        self.assertEqual(len(set(pages)), 4)
        self.assertEqual((pages[0], pages[-1]), (1, 6))

    def test_unreadable_out_of_range_and_excessive_ranges_fail(self):
        for question in ("What is on page 4?", "Read page 99", "Read pages 1 to 6"):
            with self.subTest(question=question):
                with self.assertRaises(ValueError):
                    select_passages(self.index, question)


if __name__ == "__main__":
    unittest.main()

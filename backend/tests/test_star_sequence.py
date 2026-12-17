import unittest

from analysis import analyze_transcript


class StarSequenceTests(unittest.TestCase):
    def test_detects_star_in_valid_order(self):
        transcript = (
            "When I joined the team, there was a time when we needed to ship a feature quickly. "
            "My task was to prioritize the work and coordinate with engineering. "
            "So I started by breaking the work into milestones and assigned owners. "
            "As a result, we shipped on time and improved delivery by 30 percent."
        )

        result = analyze_transcript(transcript, 180, [])
        self.assertEqual(result["structure"]["star_score"], 4)
        self.assertEqual(result["structure"]["detected"], ["situation", "task", "action", "result"])

    def test_rejects_out_of_order_markers(self):
        transcript = (
            "As a result, the team improved delivery by 30 percent. "
            "I needed to ship a feature quickly. "
            "So I started by coordinating the work and setting milestones. "
            "When I joined the team, the project was already behind."
        )

        result = analyze_transcript(transcript, 180, [])
        self.assertLess(result["structure"]["star_score"], 4)


if __name__ == "__main__":
    unittest.main()
